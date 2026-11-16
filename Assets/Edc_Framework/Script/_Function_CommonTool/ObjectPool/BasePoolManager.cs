using System;
using System.Collections.Generic;
using System.Threading;
using Cysharp.Threading.Tasks;
using UnityEngine;

public abstract class BasePool : MonoBehaviour{
    /// <summary>
    /// 创建对象
    /// </summary>
    public virtual void Create(){}

    /// <summary>
    /// 初始化对象
    /// </summary>
    public virtual void Init(){}

    /// <summary>
    /// 回收对象
    /// </summary>
    public virtual void Recycle(){}

    /// <summary>
    /// 销毁对象
    /// </summary>
    public abstract void Destroy();
    private static ObjectPoolSetting objectPool;
    protected static ObjectPoolSetting ObjectPool{
        get{
            if (objectPool == null)
            {
                objectPool = Hub.FrameworkConfig.Get<ObjectPoolSetting>("ObjectPoolSetting");
                objectPool.Init();
            }
            return objectPool;
        }
    }
}

public abstract class BasePoolManager<T> : BasePool where T : BasePool
{
    protected static GameObject prefab;
    protected static Transform parent;
    private static int createCount;
    private static IResourceOwner resourceOwner;
    private static List<T> hideObject;
    private static List<T> activeObject;
    protected static int HideObjectCount{ get{return hideObject?.Count ?? 0;}}
    protected static int ActiveObjectCount{ get{return activeObject?.Count ?? 0;}}
    protected static int CreateCount{ get{return createCount;}}
    private static UniTaskCompletionSource initialization;

    public static bool IsReady { get; private set; }
    public static bool IsInitializing => initialization != null && !IsReady;

    /// <summary>
    /// 初始化对象池；重复调用会等待同一次初始化，已就绪时直接完成。
    /// </summary>
    public static UniTask InitPool(Transform parentTransform = null, int count = 0, bool isPreloading = false){
        if (count < 0)
        {
            throw new ArgumentOutOfRangeException(nameof(count));
        }
        if (IsReady)
        {
            return UniTask.CompletedTask;
        }
        if (initialization != null)
        {
            return initialization.Task;
        }

        var completion = new UniTaskCompletionSource();
        initialization = completion;
        Init(parentTransform, count, isPreloading, completion).Forget();
        return completion.Task;
    }

    /// <summary>
    /// 初始化对象池
    /// </summary>
    private static async UniTask Init(Transform parentTransform, int count, bool isPreloading, UniTaskCompletionSource completion){
        IResourceOwner owner = null;
        try
        {
            var prefabName = (ResourceKeyAttribute)Attribute.GetCustomAttribute(typeof(T), typeof(ResourceKeyAttribute));
            if (prefabName == null)
            {
                throw new InvalidOperationException($"对象池 {typeof(T).Name} 缺少 ResourceKeyAttribute。");
            }
            var keyName = ObjectPool.GetPool(prefabName.Key).keyName;
            owner = Hub.Resources.CreateOwner($"{typeof(T).Name}Pool");
            await owner.LoadAsset(keyName);

            // 池可能在加载期间被销毁或重新初始化，旧任务不能修改新池。
            if (initialization != completion)
            {
                return;
            }
            var loadedPrefab = owner.GetAsset<GameObject>(keyName);
            if (loadedPrefab == null || loadedPrefab.GetComponent<T>() == null)
            {
                throw new InvalidOperationException($"对象池 {typeof(T).Name} 的预制体 {keyName} 不存在或缺少 {typeof(T).Name} 组件。");
            }
            prefab = loadedPrefab;
            parent = parentTransform;
            hideObject = new List<T>(count);
            activeObject = new List<T>(count);
            if (isPreloading)
            {
                for (int i = 0; i < count; i++)
                {
                    PreloadingObject();
                }
            }
            resourceOwner = owner;
            owner = null;
            IsReady = true;
            completion.TrySetResult();
        }
        catch (Exception exception)
        {
            if (initialization == completion)
            {
                ClearPool();
            }
            completion.TrySetException(exception);
        }
        finally
        {
            // 底层加载不支持取消，等加载结束后再释放未交给池的资源。
            owner?.ReleaseAll();
        }
    }

    /// <summary>
    /// 同步获取对象；必须先完成 InitPool。
    /// </summary>
    public static T GetItem()
    {
        EnsureReady();
        T item;
        bool isNew = hideObject.Count == 0;
        if (hideObject.Count > 0)
        {
            item = hideObject[0];
            hideObject.RemoveAt(0);
        }
        else
        {
            item = Create().GetComponent<T>();
        }
        activeObject.Add(item);
        try
        {
            if (isNew)
            {
                item.Create();
            }
            item.Init();
            return item;
        }
        catch
        {
            activeObject.Remove(item);
            item.Destroy();
            throw;
        }
    }

    /// <summary>
    /// 等待已启动的初始化后获取对象；取消仅影响本次等待。
    /// </summary>
    public static async UniTask<T> GetItemAsync(CancellationToken cancellationToken = default)
    {
        cancellationToken.ThrowIfCancellationRequested();
        var completion = initialization;
        if (completion == null)
        {
            throw new InvalidOperationException($"对象池 {typeof(T).Name} 尚未初始化，请先调用 InitPool。");
        }
        await completion.Task.AttachExternalCancellation(cancellationToken);
        cancellationToken.ThrowIfCancellationRequested();
        if (initialization != completion)
        {
            throw new OperationCanceledException($"对象池 {typeof(T).Name} 已被销毁。");
        }
        return GetItem();
    }

    private static void EnsureReady()
    {
        if (!IsReady)
        {
            throw new InvalidOperationException($"对象池 {typeof(T).Name} 尚未就绪，请先等待 InitPool 或使用 GetItemAsync。");
        }
    }

#region 回收对象相关
    /// <summary>
    /// 回收指定数量对象
    /// </summary>
    public static void RecycleItem(int count){
        count = Mathf.Clamp(count, 0, ActiveObjectCount);
        for (int i = 0; i < count; i++)
        {
            RecycleItem();
        }
    }

    /// <summary>
    /// 回收元素
    /// </summary>
    public static void RecycleItem(){
        EnsureReady();
        T item;
        if(activeObject.Count > 0 ){
            item = activeObject[0];
            if(item != null){
                item.Recycle();
                hideObject.Add(item);
                activeObject.RemoveAt(0);
            }
        }
        else{
            LogManager.Log("激活元素已全部回收");
        }
    }

    /// <summary>
    /// 回收指定对象
    /// </summary>
    public static void RecycleItem(T item){
        EnsureReady();
        if (item == null || !activeObject.Contains(item))
        {
            return;
        }
        item.Recycle();
        hideObject.Add(item);
        activeObject.Remove(item);
    }

    /// <summary>
    /// 回收所有对象
    /// </summary>
    public static void RecycleAllItem(){
        EnsureReady();
        foreach (var item in activeObject)
        {
            item.Recycle();
            hideObject.Add(item);
        }
        activeObject.Clear();
    }
#endregion
#region 销毁对象相关
    /// <summary>
    /// 销毁指定数量的对象
    /// </summary>
    public static void DestroyItem(int count, bool isDestroyActiveObje = false){
        if(!isDestroyActiveObje){
            count = Mathf.Clamp(count, 0, HideObjectCount);
        }
        else{
            count = Mathf.Clamp(count, 0, CreateCount);
        }
        for (int i = 0; i < count; i++)
        {
            DestroyItem(isDestroyActiveObje);
        }
    }

    /// <summary>
    /// 销毁对象
    /// </summary>
    public static void DestroyItem(bool isDestroyActiveObje = false){
        EnsureReady();
        T item;
        if(hideObject.Count > 0){
            item = hideObject[0];
            if(item != null){
                hideObject.RemoveAt(0);
                item.Destroy();
            }
        }
        else if(activeObject.Count > 0 && isDestroyActiveObje){
            item = activeObject[0];
            if(item != null){
                activeObject.RemoveAt(0);
                item.Destroy();
            }
        }
        else{
            LogManager.Log("元素已全部销毁");
        }
    }

    /// <summary>
    /// 销毁指定对象
    /// </summary>
    public static void DestroyItem(T item){
        EnsureReady();
        if (item == null || (!hideObject.Contains(item) && !activeObject.Contains(item)))
        {
            return;
        }
        if(hideObject.Contains(item)){
            hideObject.Remove(item);
        }
        else{
            activeObject.Remove(item);
        }
        item.Destroy();
    }

    /// <summary>
    /// 销毁所有未激活对象
    /// </summary>
    public static void DestroyAllHideItem(){
        EnsureReady();
        if(hideObject.Count > 0){
            foreach (var item in hideObject)
            {
                item.Destroy();
            }
            hideObject.Clear();
        }
        else{
            LogManager.LogError("没有未激活对象");
        }
    }

    /// <summary>
    /// 销毁整个池
    /// </summary>
    public static void DestroyPool()
    {
        var completion = initialization;
        ClearPool();
        completion?.TrySetCanceled();
    }

    private static void ClearPool()
    {
        IsReady = false;
        initialization = null;
        prefab = null;
        parent = null;
        var hiddenItems = hideObject;
        var activeItems = activeObject;
        var owner = resourceOwner;
        hideObject = null;
        activeObject = null;
        resourceOwner = null;
        try
        {
            if (hiddenItems != null)
            {
                foreach (var item in hiddenItems)
                {
                    if (item != null) item.Destroy();
                }
            }
            if (activeItems != null)
            {
                foreach (var item in activeItems)
                {
                    if (item != null) item.Destroy();
                }
            }
        }
        finally
        {
            createCount = 0;
            owner?.ReleaseAll();
        }
    }
#endregion   
    public override void Destroy()
    {
        createCount --;
        GameObject.Destroy(gameObject);
    }

    /// <summary>
    /// 预加载对象
    /// </summary>
    private static void PreloadingObject(){
        var item = Create().GetComponent<T>();
        hideObject.Add(item);
        item.Create();
        item.Recycle();
    }

    /// <summary>
    /// 创建对象
    /// </summary>
    private static new GameObject Create(){
        var item = parent != null ? GameObject.Instantiate(prefab, parent) : GameObject.Instantiate(prefab);
        createCount ++;
        return item;
    }
}

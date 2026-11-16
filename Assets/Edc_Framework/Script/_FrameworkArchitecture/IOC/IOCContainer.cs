using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using UnityEngine;
public interface IContainer{
    //为了方便调用Register后，可以直接调用模块中的异步方法，因此使用了通过out赋值，同时返回实例对象的方法
    T Register<T>(out T value) where T : class, IIOCComponent;
    T Register<T>(T instance, out T value) where T : class, IIOCComponent; 
    void Unregister<T>() where T : class, IIOCComponent;
}


public abstract class IOCContainer<TSingle> : IContainer
where TSingle : IOCContainer<TSingle>, new()
{
    private static TSingle instance;
    public static TSingle Instance{
        get {
            instance ??= new TSingle();
            return instance;
        }
    }

    private static readonly Dictionary<Type, IIOCComponent> iocDictionary = new();

    /// <summary>
    /// 初始化
    /// </summary>
    public static void Init()
    {
        Instance.InitContainer();
    }

    /// <summary>
    /// 初始化
    /// </summary>
    public static void Init(FrameworkManager frameworkManager)
    {
        Instance.InitContainer(frameworkManager);
    }

    /// <summary>
    /// 执行异步逻辑
    /// </summary>
    public static async UniTask PrepareAsync()
    {
        var tasks = new UniTask[iocDictionary.Count];
        var index = 0;
        foreach (var module in iocDictionary.Values)
        {
            tasks[index++] = module.PrepareAsync();
        }
        await UniTask.WhenAll(tasks);
    }

    /// <summary>
    /// 第二阶段初始化
    /// </summary>
    /// <remarks>
    /// 在所有模块注册并完成Init后，统一触发模块的Ready,用来实现模块间的依赖访问
    /// </remarks>
    public static void ReadyRegisteredModules()
    {
        foreach (var module in iocDictionary.Values)
        {
            module.Ready();
        }
    }

    /// <summary>
    /// 退出
    /// </summary>
    public static void Quit()
    {
        Instance.GameQuit();
    }

    protected virtual void InitContainer(){}
    protected virtual void InitContainer(FrameworkManager frameworkManager){}
    private void GameQuit()
    {
        var values = new List<IIOCComponent>(iocDictionary.Values);
        foreach (var value in values)
        {
            if (value is not IGameQuit gameQuit)
            {
                continue;
            }

            try
            {
                gameQuit.OnGameQuit();
            }
            catch (Exception exception)
            {
                LogManager.LogError($"对象：{value.GetType().Name} 退出回调执行失败\n{exception}");
            }
        }
        iocDictionary.Clear();
        instance = null;
    }

    /// <summary>
    /// 获取
    /// </summary>
    public static T Get<T>()where T : class, IIOCComponent
    { 
        return Instance.GetValue<T>();
    }

    /// <summary>
    /// 注册
    /// </summary>
    T IContainer.Register<T>(out T value)
    {
        var type = typeof(T);
        if(iocDictionary.ContainsKey(type)){
            LogManager.LogError($"对象：{type.Name} 被重复注册");
            value = iocDictionary[type] as T;
            return value;
        }
        var instance = Activator.CreateInstance<T>();
        value = instance;
        instance.Init();
        iocDictionary.Add(type, instance);
        return value;
    }

    /// <summary>
    /// 注册
    /// </summary>
    T IContainer.Register<T>(T instance, out T value)
    {
        var type = typeof(T);
        if(iocDictionary.ContainsKey(type)){
            LogManager.LogError($"对象：{type.Name} 被重复注册");
            value = iocDictionary[type] as T;
            return value;
        }
        value = instance;
        instance.Init();
        iocDictionary.Add(type, instance);
        return value;
    }

    /// <summary>
    /// 移除
    /// </summary>
    void IContainer.Unregister<T>()
    { 
        Instance.UnregisterValue<T>();
    } 

    private void UnregisterValue<T>()where T : class, IIOCComponent
    {
        var type = typeof(T);
        if(iocDictionary.TryGetValue(type, out var value)){
            ((T)value).Uninstall();
            iocDictionary.Remove(type);
        }
        else{
            LogManager.LogWarning($"对象：{type.Name} 未被注册");
        }
    }

    private T GetValue<T>() where T : class, IIOCComponent
    {
        var type = typeof(T);
        if(iocDictionary.TryGetValue(type, out var value)){
            return (T)value;
        }
        return null;
    }
}

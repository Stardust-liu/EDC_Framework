using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using Sirenix.OdinInspector;
using UnityEngine;

public class LocalizationFileGroup : MonoBehaviour, IAutoBindEvent
{
    [LabelText("本地化文件列表")]
    public List<TextAsset> localizationCsvFiles = new();
    public List<LocalizationGroup> localizationGroups = new();
    private LocalizationDataGroup localizationDataGroup;
    private UniTaskCompletionSource loadCompletion;
    private SystemLanguage currentShowLanguage = SystemLanguage.ChineseSimplified;
    private bool isLoad;

    private void OnEnable()
    {
        if (FrameworkManager.IsFrameworkReady)
        {
            EnsureLoadedAsync().Forget();
        }
    }

    /// <summary>
    /// 等待当前语言的本地化数据就绪。加载中时复用同一次请求。
    /// </summary>
    public UniTask EnsureLoadedAsync()
    {
        if (loadCompletion != null)
        {
            return loadCompletion.Task;
        }

        if (isLoad && currentShowLanguage == Hub.Localization.GetCurrentLanguage())
        {
            return UniTask.CompletedTask;
        }

        if (localizationDataGroup == null)
        {
            localizationDataGroup = new LocalizationDataGroup();
            localizationDataGroup.InitInfo(localizationCsvFiles, Reset, LoadComplete);
        }

        var completion = new UniTaskCompletionSource();
        loadCompletion = completion;
        LoadAsync(completion).Forget();
        return completion.Task;
    }

    private async UniTask LoadAsync(UniTaskCompletionSource completion)
    {
        try
        {
            await localizationDataGroup.LoadInfo();
        }
        catch (Exception exception)
        {
            isLoad = false;
            loadCompletion = null;
            completion.TrySetException(exception);
            return;
        }

        loadCompletion = null;
        completion.TrySetResult();
    }

    private void OnDestroy()
    {
        if (FrameworkManager.IsFrameworkReady)
        {
            localizationDataGroup?.OnDestroy();
        }
    }

    /// <summary>
    /// 重置加载状态
    /// </summary>
    private void Reset()
    {
        foreach (var item in localizationGroups)
        {
            item.Reset();
        }
    }

    /// <summary>
    /// 加载数据完成
    /// </summary>
    private void LoadComplete()
    {
        isLoad =true;
        currentShowLanguage = Hub.Localization.GetCurrentLanguage();
        foreach (var item in localizationGroups)
        {
            item.Init();
            item.RefreshContent();
        }
    }
}

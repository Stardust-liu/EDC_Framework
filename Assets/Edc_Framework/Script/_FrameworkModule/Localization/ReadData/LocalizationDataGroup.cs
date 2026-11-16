using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using Cysharp.Threading.Tasks;
using UnityEngine;

public class LocalizationDataGroup : IAutoBindEvent
{
    private List<TextAsset> localizationCsvFiles;
    private Action loadStartCallBack;
    private Action loadCompleteCallBack;


    public void InitInfo(List<TextAsset> textAssets, Action _loadStartCallBack, Action _loadCompleteCallBack)
    {
        localizationCsvFiles = textAssets;
        loadStartCallBack = _loadStartCallBack;
        loadCompleteCallBack = _loadCompleteCallBack;
        this.AddListener<ReadyChangeLanguage>(ChangeLanguage);
    }

    public async UniTask LoadInfo(SystemLanguage systemLanguage)
    {
        await AddLocalizationData(systemLanguage);
        LoadComplete();
    }

    public async UniTask LoadInfo()
    {
        loadStartCallBack.Invoke();
        await LoadInfo(Hub.Localization.GetCurrentLanguage());
    }

    public void OnDestroy()
    {
        RemoveLocalizationData(Hub.Localization.GetCurrentLanguage());
        this.RemoveListener<ReadyChangeLanguage>(ChangeLanguage);
    }

    private async void ChangeLanguage(ReadyChangeLanguage readyChangeLanguage)
    {
        ClearLocalizationData(readyChangeLanguage.lastLanguage);
        await LoadInfo(readyChangeLanguage.tagetLanguageId);
    }

    /// <summary>
    /// 添加数据
    /// </summary>
    private async UniTask AddLocalizationData(SystemLanguage systemLanguage)
    {
        var tasks = new UniTask[localizationCsvFiles.Count];
        var localization = Hub.Localization;
        for (int i = 0; i < localizationCsvFiles.Count; i++)
        {
            tasks[i] = localization.AddLocalizationData(localizationCsvFiles[i], systemLanguage);
        }
        await UniTask.WhenAll(tasks);
    }

    /// <summary>
    /// 移除数据
    /// </summary>
    private void RemoveLocalizationData(SystemLanguage systemLanguage)
    {
        var localization = Hub.Localization;
        foreach (var item in localizationCsvFiles)
        {
            localization.RemoveLocalizationData(item, systemLanguage);
        }
    }

    /// <summary>
    /// 清除数据
    /// </summary>
    private void ClearLocalizationData(SystemLanguage systemLanguage)
    {
        var localization = Hub.Localization;
        foreach (var item in localizationCsvFiles)
        {
            localization.ReleaseLocalizationData(item, systemLanguage);
        }
    }

    /// <summary>
    /// 加载数据完成
    /// </summary>
    private void LoadComplete()
    {
        loadCompleteCallBack.Invoke();
    }
}

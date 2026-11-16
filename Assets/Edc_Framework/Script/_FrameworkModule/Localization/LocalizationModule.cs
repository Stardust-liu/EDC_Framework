using System.Collections;
using System.Collections.Generic;
using ArchiveData;
using Cysharp.Threading.Tasks;
using UnityEngine;
public enum LocalizationType{
    Text,
    Asset,
    Size,
}

public class LocalizationModule : BaseIOCComponent<LanguageData>, ISendEvent
{
    private SystemLanguage CurrentLanguage{get{ return Data.currentLanguage;}}
    private LocalizationSetting localizationFontSetting;

    //多语言路径配置信息
    private Localization_FileData localization_FilePath;

    //多语言数据信息
    private Localization_TextInfoCfg localization_TextInfoCfg;
    private Localization_AssetInfoCfg localization_AssetInfoCfg;
    private Localization_SizeInfoCfg localization_SizeInfoCfg;
    public int supportedLanguageCount;
    private string[] localizationInfo;
    private SystemLanguage[] languageOrder;

    protected override void Init()
    {
        base.Init();
    }

    protected override void Ready()
    {
        base.Ready();
        localizationFontSetting = Hub.FrameworkConfig.Get<LocalizationSetting>("LocalizationFontSetting");
        InitInfoCfg();
    }

    private void InitInfoCfg()
    {
        var languageListCfg = Localization_languageListCfg.Instance.ParseData(localizationFontSetting.languageList);
        localization_FilePath = Localization_FileData.Instance;
        localization_TextInfoCfg = Localization_TextInfoCfg.Instance;
        localization_AssetInfoCfg = Localization_AssetInfoCfg.Instance;
        localization_SizeInfoCfg = Localization_SizeInfoCfg.Instance;
        localizationInfo = languageListCfg.localizationInfo;
        supportedLanguageCount = localizationInfo.Length;
        languageOrder = languageListCfg.languageOrder;
    }

    /// <summary>
	/// 获取推荐语言
	/// </summary>
    /// 如果不支持设备语言首先会检查是否支持英文，如果不支持的话就返回中文
	public SystemLanguage GetRecommendedLanguage(){
        var systemLanguage = Application.systemLanguage;
        switch (Application.systemLanguage)
        {
            case SystemLanguage.Chinese:
            case SystemLanguage.ChineseSimplified:
                    return SystemLanguage.ChineseSimplified;
        }
        if(localizationFontSetting.CheckIsSupport(systemLanguage)){
            return systemLanguage;
        }
        else{
            if(localizationFontSetting.CheckIsSupport(SystemLanguage.English)){
                return SystemLanguage.English;
            }
            else{
                return SystemLanguage.ChineseSimplified;
            }
        }
	}

    /// <summary>
	/// 改变语言
	/// </summary>
	public void ChangeLanguage(SystemLanguage languageId)
    {
        if(Data.currentLanguage != languageId){
            localization_TextInfoCfg.ClearLocalizationData();
            localization_AssetInfoCfg.ClearLocalizationData();
            localization_SizeInfoCfg.ClearLocalizationData();
            Debug.Log("当前"+CurrentLanguage);
            Debug.Log("目标"+languageId);
            this.SendEvent(new ReadyChangeLanguage(CurrentLanguage, languageId));
            Data.ChangeLanguage(languageId);
            this.SendEvent(new ChangeLanguage(languageId));
        }
	}
    
    /// <summary>
    /// 改变语言
    /// </summary>
    public void ChangeLanguage(int index)
    {
        var languageId = languageOrder[index];
        ChangeLanguage(languageId);
    }

    /// <summary>
    /// 获取当前语言
    /// </summary>
    public SystemLanguage GetCurrentLanguage(){
        return CurrentLanguage;
    }

    /// <summary>
    /// 获取当前语言索引
    /// </summary>
    public int GetCurrentLanguageIndex(){
        return System.Array.IndexOf(languageOrder, CurrentLanguage);
    }
    
    /// <summary>
    /// 获取支持语言的字符串信息
    /// </summary>
    public string[] GetLanguageInfo()
    {
        return localizationInfo;
    }

    /// <summary>
    /// 获取支持语言数量
    /// </summary>
    public int GetSupportedLanguageCount()
    {
        return supportedLanguageCount;
    }

    /// <summary>
    /// 释放对应语言的数据表文件
    /// </summary>
    public void ReleaseLocalizationData(TextAsset localizationCsvFile, SystemLanguage systemLanguage)
    {
        localization_FilePath.Release(localizationCsvFile, systemLanguage);
    }

    /// <summary>
    /// 添加数据
    /// </summary>
    public async UniTask AddLocalizationData(TextAsset localizationCsvFile, SystemLanguage systemLanguage)
    {
        if (!localization_FilePath.CheckIsParseData(localizationCsvFile))
        {
            localization_FilePath.ParseData(localizationCsvFile);
        }
        var localizationCsvData = localization_FilePath.GetLocalizationFileData(localizationCsvFile, systemLanguage);
        await localization_FilePath.LoadInfo(localizationCsvData);
        foreach (var item in localizationCsvData)
        {
            var csv = localization_FilePath.GetAsset<TextAsset>(item.resourcePath);
            switch (item.localizationType)
            {
                case LocalizationType.Text:
                    AddTextInfo(csv);
                    break;
                case LocalizationType.Size:
                    AddSizeInfo(csv);
                    break;
                case LocalizationType.Asset:
                    await AddAssetInfo(csv);
                    break;
            }
        }
    }

    /// <summary>
    /// 卸载指定配置文件、指定语言的本地化数据及其资源。
    /// </summary>
    /// <remarks>
    /// 移除对应的文本、尺寸和资源索引，释放关联的本地化资源及已加载的数据 CSV。
    /// 用于界面销毁等局部卸载
    /// </remarks>
    /// <param name="localizationCsvFile">本地化文件路径配置表，不是具体的文本、尺寸或资源数据表。</param>
    /// <param name="systemLanguage">需要卸载的已加载语言。</param>
    public void RemoveLocalizationData(TextAsset localizationCsvFile, SystemLanguage systemLanguage)
    {
        if (localization_FilePath == null ||
            !localization_FilePath.TryGetLocalizationFileData(localizationCsvFile, systemLanguage, out var localizationCsvData))
        {
            return;
        }
        foreach (var item in localizationCsvData)
        {
            var csv = localization_FilePath.GetAsset<TextAsset>(item.resourcePath);
            if (csv == null)
            {
                continue;
            }
            switch (item.localizationType)
            {
                case LocalizationType.Text:
                    RemoveTextInfo(csv);
                    break;
                case LocalizationType.Size:
                    RemoveSizeInfo(csv);
                    break;
                case LocalizationType.Asset:
                    RemoveAssetInfo(csv);
                    break;
            }
        }
        localization_FilePath.Release(localizationCsvData);
    }
#region 文本信息
    /// <summary>
    /// 增加本地化文本信息
    /// </summary>
    private void AddTextInfo(TextAsset csv)
    {
        localization_TextInfoCfg.AddLocalizationAsset(csv);
    }

    /// <summary>
    /// 移除本地化文本信息
    /// </summary>
    private void RemoveTextInfo(TextAsset csv){
        localization_TextInfoCfg.RemoveLocalizationAsset(csv);
    }

    /// <summary>
    /// 获取本地化文字
    /// </summary>
    public string GetLocalizationText(string key){
        return localization_TextInfoCfg.GetLocalizationText(key);
    }

    /// <summary>
    /// 获取字体信息
    /// </summary>
    public FontSetting GetFontSetting(){
        return localizationFontSetting.GetFontSetting(CurrentLanguage);
    }
#endregion
#region Asset信息
    /// <summary>
    /// 增加本地化Asset信息
    /// </summary>
    private async UniTask AddAssetInfo(TextAsset csv){
        localization_AssetInfoCfg.AddLocalizationAsset(csv);
        await localization_AssetInfoCfg.LoadInfo();
    }

    /// <summary>
    /// 移除本地化Asset信息
    /// </summary>
    private void RemoveAssetInfo(TextAsset csv){
        localization_AssetInfoCfg.RemoveLocalizationAsset(csv);
    }

    /// <summary>
    /// 获取本地化Asset信息
    /// </summary>
    public T GetLocalizationAsset<T>(string key) where T : Object
    {
        return localization_AssetInfoCfg.GetLocalizationAsset<T>(key);
    }
#endregion
#region 尺寸信息
    /// <summary>
    /// 增加本地化尺寸信息
    /// </summary>
    private void AddSizeInfo(TextAsset csv){
        localization_SizeInfoCfg.AddLocalizationAsset(csv);
    }

    /// <summary>
    /// 移除本地化尺寸信息
    /// </summary>
    private void RemoveSizeInfo(TextAsset csv){
        localization_SizeInfoCfg.RemoveLocalizationAsset(csv);
    }

    /// <summary>
    /// 获取本地化尺寸
    /// </summary>
    public Vector2 GetLocalizationSize(string key){
        return localization_SizeInfoCfg.GetLocalizationSize(key);
    }
#endregion
}

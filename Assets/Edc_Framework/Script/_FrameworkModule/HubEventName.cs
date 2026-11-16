using System.Collections;
using System.Collections.Generic;
using JetBrains.Annotations;
using UnityEngine;

/// <summary>
/// logo动画播放完成
/// </summary>
public struct LogoPlaybackCompleted{}

/// <summary>
/// 开始加载场景
/// </summary>
public class LoadSceneBegin{
    public string sceneName;
    public LoadSceneBegin(string _sceneName){
        sceneName = _sceneName;
    }
}

/// <summary>
/// 加载场景结束
/// </summary>
public class LoadSceneEnd{
    public string sceneName;
    public LoadSceneEnd(string _sceneName){
        sceneName = _sceneName;
    }
}

/// <summary>
/// 更新UI边距
/// </summary>
public struct UpdateMargins{}

/// <summary>
/// 准备切换语言：旧语言数据已全局清空，但模块的当前语言尚未更新。
/// </summary>
/// <remarks>
/// 监听者应使用 tagetLanguageId 加载新语言数据，不要通过查询当前语言来确定加载目标。
/// 此事件仅通知开始切换，不表示新语言的数据已经加载完成。
/// </remarks>
public class ReadyChangeLanguage
{
    /// <summary>
    /// 切换前使用的旧语言，用于释放旧语言的数据表
    /// </summary>
    public SystemLanguage lastLanguage;

    /// <summary>
    /// 本次要切换到的目标语言，用于加载新语言的数据
    /// </summary>
    public SystemLanguage tagetLanguageId;
    public ReadyChangeLanguage(SystemLanguage _currentLanguage, SystemLanguage _tagetLanguageId)
    {
        lastLanguage = _currentLanguage;
        tagetLanguageId = _tagetLanguageId;
    }
}

/// <summary>
/// 修改语言
/// </summary>
public class ChangeLanguage
{
    public SystemLanguage languageId;
    public ChangeLanguage(SystemLanguage _changeLanguage)
    {
        languageId = _changeLanguage;
    }
}

/// <summary>
/// 获得成就
/// </summary>
public class UnlockAchievement{
    public string unlockAchievement;
    public UnlockAchievement(string _unlockAchievement){
        unlockAchievement = _unlockAchievement;
    }
}

/// <summary>
/// 更新成就进度
/// </summary>
public class UpdateAchievementSchedule{
    public string unlockAchievement;
    public int schedule;
    public UpdateAchievementSchedule(string _unlockAchievement, int _schedule){
        unlockAchievement = _unlockAchievement;
        schedule = _schedule;
    }
}

/// <summary>
/// 更新红点状态（起点与分支节点）
/// </summary>
public class UpdateRedDotNodeState{
    public RedDotNode redDotNode;
    public UpdateRedDotNodeState(RedDotNode _redDotNode){
        redDotNode = _redDotNode;
    }
}

/// <summary>
/// 更新红点状态（末端节点）
/// </summary>
public class UpdateRedDotLeafNodeState
{
    public RedDotLeafNode redDotLeafNode;
    public UpdateRedDotLeafNodeState(RedDotLeafNode _redDotLeafNode)
    {
        redDotLeafNode = _redDotLeafNode;
    }
}

public class ChangeInteractionState
{
    public bool interactionState;
    public ChangeInteractionState(bool _interactionState)
    {
        interactionState = _interactionState;
    }
}

using UnityEngine;

/// <summary>
/// UI 开始显示时播放配置的音效。
/// </summary>
public class UISoundPlayerOnShow : MonoBehaviour
{
    [Tooltip("UI 开始显示时播放的音效资源路径。")]
    public string assetsPath;

    private BaseUI ownerUI;

    private void Awake()
    {
        ownerUI = GetComponentInParent<BaseUI>(true);
        if (ownerUI == null)
        {
            Debug.LogWarning("UISoundPlayerOnShow 需要挂在 UI 或其子物体上。", this);
            return;
        }

        ownerUI.ShowStarted += PlaySound;
    }

    /// <summary>
    /// 播放 UI 打开音效。
    /// </summary>
    public void PlaySound()
    {
        if (!isActiveAndEnabled || string.IsNullOrEmpty(assetsPath))
        {
            return;
        }

        Hub.Audio.PlaySoundEffect(assetsPath);
    }

    private void OnDestroy()
    {
        if (ownerUI != null)
        {
            ownerUI.ShowStarted -= PlaySound;
        }
    }
}

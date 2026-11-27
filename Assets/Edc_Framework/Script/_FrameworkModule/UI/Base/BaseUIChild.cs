using UnityEngine;

/// <summary>
/// 接收所属面板的开关与解绑通知。
/// </summary>
public interface IUIChild
{
    void OnPanelShowStarted();
    void OnPanelShown();
    void OnPanelHideStarted();
    void OnPanelHidden();
    void OnPanelDetached();
}

public abstract class BaseUIChild : MonoBehaviour, IUIChild
{
    public virtual void OnPanelShowStarted() { }
    public virtual void OnPanelShown() { }
    public virtual void OnPanelHideStarted() { }
    public virtual void OnPanelHidden() { }
    public virtual void OnPanelDetached() { }

#if UNITY_EDITOR
    protected virtual void Reset()
    {
        if (Application.isPlaying) return;

        BaseUI panel = GetComponentInParent<BaseUI>(true);
        if (panel != null)
        {
            panel.RegisterUIChildInEditor(this);
        }
    }
#endif
}

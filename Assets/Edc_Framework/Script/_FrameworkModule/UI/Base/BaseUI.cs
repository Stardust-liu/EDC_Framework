using System;
using Cysharp.Threading.Tasks;
using UnityEngine;

public abstract partial class BaseUI : MonoBehaviour, IBaseUI, ISendCommand, ISendQuery, IBindEvent
{

    private BaseUITransition uiTransition;
    private Action showFinishCallBack_Anim;
    private Action hideFinishCallBack_Anim;
    private Func<bool> isShowFinishValid;
    private Func<bool> isHideFinishValid;
    private bool isShowFinished;
    private bool isHideFinished;

    public event Action ShowStarted;
    public event Action HideStarted;

    async UniTask IBaseUI.Init(Func<bool> _isShowFinishValid, Func<bool> _isHideFinishValid)
    {
        isShowFinishValid = _isShowFinishValid;
        isHideFinishValid = _isHideFinishValid;
        await PrepareLocalizationAsync();
        CacheTransition();
        Init();
    }

    void IBaseUI.Open(Action _showFinishCallBack)
    {
        showFinishCallBack_Anim = _showFinishCallBack;
        isShowFinished = false;
        isHideFinished = false;
        StartShow();
        NotifyUIChildren(ChildPanelState.Showing);
        if (childPanelState == ChildPanelState.Showing) PlayShowAnimation();
    }
    void IBaseUI.Close(Action _hideFinishCallBack)
    {
        hideFinishCallBack_Anim = _hideFinishCallBack;
        isShowFinished = false;
        isHideFinished = false;
        StartHide();
        NotifyUIChildren(ChildPanelState.Hiding);
        if (childPanelState == ChildPanelState.Hiding) PlayHideAnimation();
    }

    void IBaseUI.DestroyPanel()
    {
        NotifyUIChildren(ChildPanelState.Detached);
        DestroyPanel();
    }

    void IBaseUI.CompleteHide()
    {
        MoveToHideParent();
    }


    /// <summary>
    /// 初始化(创建UI物体后调用一次)
    /// </summary>
    protected virtual void Init() { }

    /// <summary>
    /// 准备打开
    /// </summary>
    protected virtual void StartShow()
    {
        MoveToShowParent();
        ShowStarted?.Invoke();
    }

    /// <summary>
    /// 准备隐藏
    /// </summary>
    protected virtual void StartHide()
    {
        HideStarted?.Invoke();
    }

    /// <summary>
    /// 打开完成
    /// </summary>
    public void ShowFinish()
    {
        if (isShowFinished)
        {
            return;
        }
        if (isShowFinishValid == null || isShowFinishValid())
        {
            isShowFinished = true;
            OnShowFinish();
            NotifyUIChildren(ChildPanelState.Shown);
            showFinishCallBack_Anim?.Invoke();
            showFinishCallBack_Anim = null;
        }
    }

    /// <summary>
    /// 打开完成
    /// </summary>
    protected virtual void OnShowFinish(){}

    /// <summary>
    /// 隐藏完成
    /// </summary>
    public void HideFinish()
    {
        if (isHideFinished)
        {
            return;
        }
        if (isHideFinishValid == null || isHideFinishValid())
        {
            isHideFinished = true;
            OnHideFinish();
            NotifyUIChildren(ChildPanelState.Hidden);
            hideFinishCallBack_Anim?.Invoke();
            hideFinishCallBack_Anim = null;
        }
    }

    /// <summary>
    /// 隐藏完成
    /// </summary>
    protected virtual void OnHideFinish(){}

    /// <summary>
    /// 移动到指定父物体
    /// </summary>
    protected void MoveToParent(PanelManager panelManager, bool isShow)
    {
        if (isShow)
        {
            var parent = panelManager.Parent_2DUI;
            if (transform.parent != parent)
            {
                transform.SetParent(parent, false);
            }
        }
        else
        {
            var parent = panelManager.Parent_2DUI_Hide;
            transform.SetParent(parent, false);
        }
    }

    /// <summary>
    /// 销毁界面
    /// </summary>
    protected virtual void DestroyPanel()
    {
        Destroy(gameObject);
    }

    protected abstract void MoveToShowParent();
    protected abstract void MoveToHideParent();

    protected T CreateModel<T>() where T : IBaseUI_Model, new()
    {
        var model = new T();
        model.Init();
        return model;
    }

    private void PlayShowAnimation()
    {
        if (uiTransition != null)
        {
            uiTransition.PlayShow(ShowFinish);
        }
        else
        {
            ShowFinish();
        }
    }

    private void PlayHideAnimation()
    {
        if (uiTransition != null)
        {
            uiTransition.PlayHide(HideFinish);
        }
        else
        {
            HideFinish();
        }
    }

    private void CacheTransition()
    {
        if (uiTransition == null)
        {
            TryGetComponent(out uiTransition);
        }
    }

    private UniTask PrepareLocalizationAsync()
    {
        return TryGetComponent<LocalizationFileGroup>(out var localizationFiles)
            ? localizationFiles.EnsureLoadedAsync()
            : UniTask.CompletedTask;
    }

#if UNITY_EDITOR
    protected virtual void Reset()
    {
        TryGetComponent(out uiTransition);
        if (Application.isPlaying) return;

        RefreshUIChildren();
        // 已有子组件可能原先属于外层面板。添加新的面板组件后重新划分归属。
        var parent = transform.parent;
        if (parent == null) return;

        var parentPanel = parent.GetComponentInParent<BaseUI>(true);
        if (parentPanel != null)
        {
            parentPanel.RefreshUIChildren();
        }
    }
#endif
}

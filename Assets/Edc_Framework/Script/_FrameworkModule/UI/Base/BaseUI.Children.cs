using System;
using System.Collections.Generic;
using Sirenix.OdinInspector;
using UnityEngine;
#if UNITY_EDITOR
using UnityEditor;
#endif

public abstract partial class BaseUI
{
    [SerializeField, ReadOnly, LabelText("子组件")]
    private List<MonoBehaviour> uiChildren = new List<MonoBehaviour>();

    private enum ChildPanelState
    {
        Initial,
        Showing,
        Shown,
        Hiding,
        Hidden,
        Detached
    }

    private ChildPanelState childPanelState;
    private int childListVersion;

    /// <summary>
    /// 注册属于本面板的子组件。运行中新注册的组件会收到面板当前的显示状态。
    /// </summary>
    public bool RegisterUIChild(MonoBehaviour child)
    {
        if (child == null || !(child is IUIChild) || childPanelState == ChildPanelState.Detached ||
            child.GetComponentInParent<BaseUI>(true) != this)
        {
            return false;
        }

#if UNITY_EDITOR
        if (!Application.isPlaying)
        {
            return RegisterUIChildInEditor(child);
        }
#endif

        if (uiChildren.Contains(child)) return false;

        uiChildren.Add(child);
        childListVersion++;
        var currentState = childPanelState;
        if (currentState == ChildPanelState.Shown)
        {
            NotifyUIChild(child, ChildPanelState.Showing);
            if (childPanelState != currentState || !uiChildren.Contains(child)) return true;
        }
        NotifyUIChild(child, currentState);
        return true;
    }

    /// <summary>
    /// 在运行中移除或回收子组件前解除注册。
    /// </summary>
    public bool UnregisterUIChild(MonoBehaviour child)
    {
        if (child == null) return false;

        int index = uiChildren.IndexOf(child);
        if (index < 0) return false;

#if UNITY_EDITOR
        if (!Application.isPlaying)
        {
            Undo.RecordObject(this, "移除 UI 子组件");
            uiChildren.RemoveAt(index);
            SaveUIChildReferences();
            return true;
        }
#endif

        uiChildren.RemoveAt(index);
        childListVersion++;
        NotifyUIChild(child, ChildPanelState.Detached);
        return true;
    }

    private void NotifyUIChildren(ChildPanelState state)
    {
        childPanelState = state;
        if (uiChildren.Count == 0) return;

        // 回调可能注册或注销组件。遍历当次通知开始时的列表，新增组件由注册入口同步。
        int version = childListVersion;
        foreach (var child in uiChildren.ToArray())
        {
            if (childPanelState != state) break;
            if (version != childListVersion && !uiChildren.Contains(child)) continue;
            NotifyUIChild(child, state);
        }
    }

    private static void NotifyUIChild(MonoBehaviour child, ChildPanelState state)
    {
        if (child == null || !(child is IUIChild callbacks)) return;

        try
        {
            switch (state)
            {
                case ChildPanelState.Showing:
                    callbacks.OnPanelShowStarted();
                    break;
                case ChildPanelState.Shown:
                    callbacks.OnPanelShown();
                    break;
                case ChildPanelState.Hiding:
                    callbacks.OnPanelHideStarted();
                    break;
                case ChildPanelState.Hidden:
                    callbacks.OnPanelHidden();
                    break;
                case ChildPanelState.Detached:
                    callbacks.OnPanelDetached();
                    break;
            }
        }
        catch (Exception exception)
        {
            Debug.LogException(exception, child);
        }
    }

#if UNITY_EDITOR
    internal bool RegisterUIChildInEditor(MonoBehaviour child)
    {
        if (uiChildren.Contains(child)) return false;

        Undo.RecordObject(this, "添加 UI 子组件");
        uiChildren.Add(child);
        SaveUIChildReferences();
        return true;
    }

    [Button("刷新子组件"), HideInPlayMode]
    [ContextMenu("刷新子组件")]
    private void RefreshUIChildren()
    {
        if (Application.isPlaying) return;

        var found = new List<MonoBehaviour>();
        foreach (var child in GetComponentsInChildren<MonoBehaviour>(true))
        {
            if (child is IUIChild && child.GetComponentInParent<BaseUI>(true) == this)
            {
                found.Add(child);
            }
        }

        if (found.Count == uiChildren.Count)
        {
            bool matches = true;
            for (int i = 0; i < found.Count; i++)
            {
                if (found[i] == uiChildren[i]) continue;
                matches = false;
                break;
            }
            if (matches) return;
        }

        Undo.RecordObject(this, "刷新 UI 子组件");
        uiChildren = found;
        SaveUIChildReferences();
    }

    private void SaveUIChildReferences()
    {
        EditorUtility.SetDirty(this);
        if (PrefabUtility.IsPartOfPrefabInstance(this))
        {
            PrefabUtility.RecordPrefabInstancePropertyModifications(this);
        }
    }
#endif
}

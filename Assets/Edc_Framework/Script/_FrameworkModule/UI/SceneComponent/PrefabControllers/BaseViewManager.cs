using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public abstract class BaseViewManager : PanelManager, IBindEvent
{
    public RectTransform rectTransformManager;
    private const int margin = 100;

    protected override void Init()
    {
        base.Init();
        this.AddListener<UpdateMargins>(SetMargins);
    }

    /// <summary>
    /// 设置页边距
    /// </summary>
    private void SetMargins()
    {
        var uiModule = Hub.UI;
        var horizontalMargin = Mathf.Lerp(margin,  0, uiModule.HorizontalMargin);
        var verticalMargin = Mathf.Lerp(margin,  0, uiModule.VerticalMargin);

        var offsetMin = new Vector2(horizontalMargin, verticalMargin);
        var offsetMax = new Vector2(-horizontalMargin, -verticalMargin);

        rectTransformManager.offsetMin = offsetMin;
        rectTransformManager.offsetMax = offsetMax;
    }
}

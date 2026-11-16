using System;
using DG.Tweening;
using UnityEngine;

public class ScreenTransitionModule : BaseMonoIOCComponent
{
    public TweenColor fadeTween;
    private static Color transparentColor = new Color(1, 1, 1, 0);
    private bool holdsInteractionLock;

    /// <summary>
    /// 淡入
    /// </summary>
    public Tweener FadeIn(Color color, float fadeInTime, Action onComplete = null)
    {
        if (!holdsInteractionLock)
        {
            holdsInteractionLock = true;
            Hub.Interaction.DisableInteraction();
        }

        fadeTween.startColor = color * transparentColor;
        fadeTween.targetColor = color;
        fadeTween.SetDuration(fadeInTime);
        fadeTween.SetToStart();
        var tween = fadeTween.Play();
        if (onComplete != null)
        {
            tween.OnComplete(() => onComplete());
        }
        return tween;
    }

    /// <summary>
    /// 淡出
    /// </summary>
    public Tweener FadeOut(float fadeInTime = -1, Action onComplete = null){
        fadeTween.SetDuration(fadeInTime);
        return fadeTween.Play(false).OnComplete(() =>
        {
            if (holdsInteractionLock)
            {
                holdsInteractionLock = false;
                Hub.Interaction.EnableInteraction();
            }

            onComplete?.Invoke();
        });
    }
}

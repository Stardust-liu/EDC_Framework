using DG.Tweening;
using TMPro;

public class LogoView : BaseView, ISendEvent
{
    public TextMeshProUGUI Logo_Text_1;
    public TextMeshProUGUI Logo_Text_2;
    private Sequence showSequence;

    protected override void OnShowFinish()
    {
        base.OnShowFinish();
        ShowAnim();
    }

    private void ShowAnim()
    {
        showSequence?.Kill();

        Logo_Text_1.alpha = 0;
        Logo_Text_2.alpha = 0;

        showSequence = DOTween.Sequence()
            .Append(Logo_Text_1.DOFade(1, 1).SetEase(Ease.OutSine))
            .Append(Logo_Text_1.DOFade(0, 1).SetEase(Ease.InSine))
            .Append(Logo_Text_2.DOFade(1, 1).SetEase(Ease.OutSine))
            .Append(Logo_Text_2.DOFade(0, 1).SetEase(Ease.InSine))
            .Append(Hub.ScreenTransition.FadeIn(UnityEngine.Color.white, WaitTime.slow))
            .AppendCallback(() =>
            {
                this.SendEvent<LogoPlaybackCompleted>();
            })
            .SetLink(gameObject, LinkBehaviour.KillOnDestroy)
            .OnKill(() => showSequence = null);
    }
}

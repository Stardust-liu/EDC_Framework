using System;
using Cysharp.Threading.Tasks;
using Sirenix.OdinInspector;
using UnityEngine;

[CreateNodeMenu("Game/通用节点/播放音效")]
public class SoundEffectNode : ActionNode
{
    [LabelText("音效 ID")]
    public string audioId;
    [LabelText("播放前停止所有音效")]
    public bool stopAllSoundEffectsBeforePlay;
    [LabelText("延迟播放时间")]
    public float delaySeconds;

    public override void InvokeNode()
    {
        if (delaySeconds > 0f)
        {
            WaitPlaySoundEffect().Forget();
        }
        else
        {
            PlaySoundEffect();
        }
    }

    private async UniTask WaitPlaySoundEffect()
    {
        await UniTask.Delay(TimeSpan.FromSeconds(delaySeconds), DelayType.DeltaTime);
        PlaySoundEffect();
    }

    private void PlaySoundEffect()
    {
        if (stopAllSoundEffectsBeforePlay)
        {
            Hub.Audio.StopAllSoundEffect();
        }
        Hub.Audio.PlaySoundEffect(audioId);   
    }

    public override string GetNodeTitle()
    {
        return "播放音效";
    }
}

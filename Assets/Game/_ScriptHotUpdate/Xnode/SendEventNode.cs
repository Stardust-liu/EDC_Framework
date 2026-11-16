using System;
using System.Collections;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using Sirenix.OdinInspector;
using UnityEngine;
[CreateNodeMenu("Game/通用节点/发送事件")]
public class SendEventNode : ActionNode, ISendEvent
{
    [LabelText("事件类型ID")]
    public Type audioId;
    [LabelText("延迟发送时间")]
    public float delaySeconds;

    public override void InvokeNode()
    {
        if (delaySeconds > 0f)
        {
            WaitSendEvent().Forget();
        }
        else
        {
            SendEvent();
        }
    }

    private async UniTask WaitSendEvent()
    {
        await UniTask.Delay(TimeSpan.FromSeconds(delaySeconds), DelayType.DeltaTime);
        SendEvent();
    }

    /// <summary>
    /// 发送事件
    /// </summary>
    private void SendEvent()
    {
        this.SendEvent<Type>();
    }

    public override string GetNodeTitle()
    {
        return "发送事件";
    }
}

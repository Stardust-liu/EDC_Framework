using System;
using System.Threading;
using Cysharp.Threading.Tasks;

public abstract class BaseState<StateId> : IState<StateId> where StateId : struct, Enum
{
    UniTask IState<StateId>.EnterAsync(CancellationToken cancellationToken)
    {
        return OnEnterAsync(cancellationToken);
    }

    UniTask IState<StateId>.ExecuteAsync(CancellationToken cancellationToken)
    {
        return OnExecuteAsync(cancellationToken);
    }

    StateTransition<StateId> IState<StateId>.GetTransition()
    {
        return OnGetTransition();
    }

    UniTask IState<StateId>.ExitAsync()
    {
        return OnExitAsync();
    }

    /// <summary>
    /// 进入状态
    /// </summary>
    protected virtual UniTask OnEnterAsync(CancellationToken cancellationToken)
    {
        return UniTask.CompletedTask;
    }

    /// <summary>
    /// 执行状态
    /// </summary>
    protected abstract UniTask OnExecuteAsync(CancellationToken cancellationToken);

    /// <summary>
    /// 跳转到下一状态
    /// </summary>
    protected abstract StateTransition<StateId> OnGetTransition();

    /// <summary>
    /// 离开状态
    /// </summary>
    protected virtual UniTask OnExitAsync()
    {
        return UniTask.CompletedTask;
    }

    /// <summary>
    /// 返回跳转到指定状态的结果
    /// </summary>
    protected StateTransition<StateId> To(StateId nextStateId)
    {
        return new StateTransition<StateId>(nextStateId);
    }

    /// <summary>
    /// 返回结束状态机流程的结果
    /// </summary>
    protected StateTransition<StateId> Complete()
    {
        return default;
    }
}

public readonly struct StateTransition<StateId> where StateId : struct, Enum
{
    internal StateTransition(StateId nextStateId)
    {
        HasNextState = true;
        TargetStateId = nextStateId;
    }

    public bool HasNextState { get; }
    public StateId TargetStateId { get; }
}

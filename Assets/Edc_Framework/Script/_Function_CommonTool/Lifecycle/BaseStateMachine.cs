using System;
using System.Collections.Generic;
using System.Threading;
using Cysharp.Threading.Tasks;

public abstract class BaseStateMachine<StateId> where StateId : struct, Enum
{
    private readonly Dictionary<StateId, IState<StateId>> states = new();
    private StateId currentStateId;
    private CancellationTokenSource runCancellation;
    public bool IsRunning { get; private set; }
    public bool HasCurrentState { get; private set; }
    protected abstract StateId InitialStateId { get; }

    /// <summary>
    /// 运行状态机
    /// </summary>
    public async UniTask Run(Action onCompleted = null, Action onCancelled = null, Action<Exception> onFailed = null)
    {
        if (runCancellation != null)
        {
            throw new InvalidOperationException("状态机已处于运行状态");
        }

        runCancellation = new CancellationTokenSource();
        try
        {
            InitStateMachine();

            await RunCoreAsync(runCancellation.Token);
            runCancellation.Token.ThrowIfCancellationRequested();
            onCompleted?.Invoke();
        }
        catch (OperationCanceledException) when (runCancellation.IsCancellationRequested)
        {
            onCancelled?.Invoke();
        }
        catch (Exception exception)
        {
            if (onFailed == null)
            {
                throw;
            }

            onFailed(exception);
        }
        finally
        {
            ExitStateMachine();
        }
    }

    /// <summary>
    /// 取消状态机剩余流程
    /// </summary>
    public void Cancel()
    {
        runCancellation?.Cancel();
    }

    /// <summary>
    /// 初始化状态机
    /// </summary>
    protected abstract void InitStateMachine();

    /// <summary>
    /// 退出状态机
    /// </summary>
    protected virtual void ExitStateMachine()
    {
        states.Clear();
        runCancellation.Dispose();
        runCancellation = null;
    }

    /// <summary>
    /// 获取当前状态
    /// </summary>
    public bool TryGetCurrentStateId(out StateId stateId)
    {
        stateId = currentStateId;
        return HasCurrentState;
    }

    /// <summary>
    /// 注册状态
    /// </summary>
    protected void RegisterState(StateId stateId, IState<StateId> state)
    {
        if (IsRunning)
        {
            throw new InvalidOperationException("状态机运行时无法注册状态");
        }

        if (state == null)
        {
            throw new ArgumentNullException(nameof(state));
        }

        if (!states.TryAdd(stateId, state))
        {
            throw new InvalidOperationException($"状态 {stateId} 已注册");
        }
    }

    /// <summary>
    /// 移除已注册的状态
    /// </summary>
    protected bool RemoveState(StateId stateId)
    {
        if (IsRunning)
        {
            throw new InvalidOperationException("状态机运行时无法移除状态");
        }
        return states.Remove(stateId);
    }

    /// <summary>
    /// 运行状态机
    /// </summary>
    private async UniTask RunCoreAsync(CancellationToken cancellationToken)
    {
        IsRunning = true;
        var transition = new StateTransition<StateId>(InitialStateId);
        try
        {
            while (transition.HasNextState)
            {
                cancellationToken.ThrowIfCancellationRequested();

                if (!states.TryGetValue(transition.TargetStateId, out var state))
                {
                    throw new InvalidOperationException($"状态 {transition.TargetStateId} 未注册");
                }

                currentStateId = transition.TargetStateId;
                HasCurrentState = true;

                try
                {
                    await state.EnterAsync(cancellationToken);
                    cancellationToken.ThrowIfCancellationRequested();
                    await state.ExecuteAsync(cancellationToken);
                    cancellationToken.ThrowIfCancellationRequested();
                    transition = state.GetTransition();
                }
                finally
                {
                    try
                    {
                        await state.ExitAsync();
                    }
                    finally
                    {
                        HasCurrentState = false;
                    }
                }
            }
        }
        finally
        {
            HasCurrentState = false;
            IsRunning = false;
        }
    }
}

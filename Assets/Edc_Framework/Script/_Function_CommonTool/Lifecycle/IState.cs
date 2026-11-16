using System;
using System.Threading;
using Cysharp.Threading.Tasks;

public interface IState<StateId> where StateId : struct, Enum
{
    /// <summary>
    /// 获取执行完成后的状态跳转
    /// </summary>
    StateTransition<StateId> GetTransition();

    /// <summary>
    /// 进入状态
    /// </summary>
    UniTask EnterAsync(CancellationToken cancellationToken);

    /// <summary>
    /// 执行状态
    /// </summary>
    UniTask ExecuteAsync(CancellationToken cancellationToken);

    /// <summary>
    /// 退出状态
    /// </summary>
    UniTask ExitAsync();
}

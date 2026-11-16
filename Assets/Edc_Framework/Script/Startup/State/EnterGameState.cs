using System.Threading;
using Cysharp.Threading.Tasks;

public sealed class EnterGameState : BaseState<GameStartupStateId>
{
    protected override UniTask OnExecuteAsync(CancellationToken cancellationToken)
    {
        return HotUpdateLoader.EnterGame();
    }

    protected override StateTransition<GameStartupStateId> OnGetTransition()
    {
        return Complete();
    }
}

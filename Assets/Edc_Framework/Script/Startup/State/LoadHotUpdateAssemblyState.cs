using System.Threading;
using Cysharp.Threading.Tasks;

public class LoadHotUpdateAssemblyState : BaseState<GameStartupStateId>
{
    protected override UniTask OnExecuteAsync(CancellationToken cancellationToken)
    {
        return HotUpdateLoader.Load().AttachExternalCancellation(cancellationToken);
    }

    protected override StateTransition<GameStartupStateId> OnGetTransition()
    {
        return To(GameStartupStateId.InitGame);
    }
}

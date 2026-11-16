using System.Threading;
using Cysharp.Threading.Tasks;

public sealed class InitGameState : BaseState<GameStartupStateId>
{
    private readonly GameStartInfo startInfo;

    public InitGameState(GameStartInfo startInfo)
    {
        this.startInfo = startInfo;
    }

    protected override async UniTask OnExecuteAsync(CancellationToken cancellationToken)
    {
        await HotUpdateLoader.Init(startInfo);
        await HotUpdateLoader.PrepareAsync();
        await HotUpdateLoader.ReadyRegisteredModules();
    }

    protected override StateTransition<GameStartupStateId> OnGetTransition()
    {
        return To(GameStartupStateId.EnterGame);
    }
}

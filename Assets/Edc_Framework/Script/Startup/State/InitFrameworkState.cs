using System.Threading;
using Cysharp.Threading.Tasks;

public sealed class InitFrameworkState : BaseState<GameStartupStateId>
{
    private readonly FrameworkManager framework;

    public InitFrameworkState(FrameworkManager framework)
    {
        this.framework = framework;
    }

    protected override async UniTask OnExecuteAsync(CancellationToken cancellationToken)
    {
        Hub.Init(framework);
        await Hub.PrepareAsync();
        Hub.ReadyRegisteredModules();
        FrameworkManager.MarkFrameworkReady();
        LogManager.Log("框架初始化完成");
    }

    protected override StateTransition<GameStartupStateId> OnGetTransition()
    {
        return To(GameStartupStateId.PlayLogo);
    }
}

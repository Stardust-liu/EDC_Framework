using System.Threading;
using Cysharp.Threading.Tasks;

public sealed class PlayLogoState : BaseState<GameStartupStateId>, IBindEvent
{
    private readonly bool isShowLogo;
    private readonly bool checkForUpdatesOnStartup;

    public PlayLogoState(bool showLogo, bool checkForUpdatesOnStartup)
    {
        isShowLogo = showLogo;
        this.checkForUpdatesOnStartup = checkForUpdatesOnStartup;
    }

    protected override async UniTask OnExecuteAsync(CancellationToken cancellationToken)
    {
        if (!isShowLogo)
        {
            return;
        }


        var completion = new UniTaskCompletionSource();
        this.AddListener<LogoPlaybackCompleted>(OnLogoCompleted);
        try
        {
            Hub.View.ChangeView<LogoView_C>();
            await completion.Task.AttachExternalCancellation(cancellationToken);
        }
        finally
        {
            this.RemoveListener<LogoPlaybackCompleted>(OnLogoCompleted);
        }

        void OnLogoCompleted()
        {
            completion.TrySetResult();
        }
    }

    protected override StateTransition<GameStartupStateId> OnGetTransition()
    {
        return To(checkForUpdatesOnStartup ? GameStartupStateId.UpdateResources : GameStartupStateId.LoadHotUpdateAssembly);
    }
}

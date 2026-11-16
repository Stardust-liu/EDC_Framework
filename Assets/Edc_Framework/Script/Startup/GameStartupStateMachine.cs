public enum GameStartupStateId
{
    InitFramework,//初始化框架
    PlayLogo,//播放logo
    UpdateResources,//加载资源
    LoadHotUpdateAssembly,//加载热更新程序
    InitGame,//初始化游戏模块
    EnterGame//进入游戏
}

public sealed class GameStartupStateMachine : BaseStateMachine<GameStartupStateId>
{
    private readonly FrameworkManager framework;
    private readonly GameStartInfo startInfo;
    protected override GameStartupStateId InitialStateId
    {
        get
        {
            return GameStartupStateId.InitFramework;
        }
    }

    public GameStartupStateMachine(FrameworkManager framework, GameStartInfo startInfo)
    {
        this.framework = framework;
        this.startInfo = startInfo;
    }

    protected override void InitStateMachine()
    {
        RegisterState(GameStartupStateId.InitFramework, new InitFrameworkState(framework));
        RegisterState(GameStartupStateId.PlayLogo, new PlayLogoState(startInfo.IsShowLogo, startInfo.CheckForUpdatesOnStartup));
        RegisterState(GameStartupStateId.LoadHotUpdateAssembly, new LoadHotUpdateAssemblyState());
        RegisterState(GameStartupStateId.InitGame, new InitGameState(startInfo));
        RegisterState(GameStartupStateId.EnterGame, new EnterGameState());
        if (startInfo.CheckForUpdatesOnStartup)
        {
            RegisterState(GameStartupStateId.UpdateResources, new UpdateResourcesState());
        }
    }
}

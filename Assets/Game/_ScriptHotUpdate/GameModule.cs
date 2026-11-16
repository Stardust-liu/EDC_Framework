public partial class GameModule : IOCContainer<GameModule>
{
    private static GameConfigManager gameConfig;
    public static GameConfigManager GameConfig => gameConfig;

    protected override void InitContainer()
    {
        var container = (IContainer)Instance;
        container.Register(out gameConfig);
        RegisterAceDemoModules(container);
        RegisterAvgDemoModules(container);
    }

    partial void RegisterAceDemoModules(IContainer container);
    partial void RegisterAvgDemoModules(IContainer container);
}

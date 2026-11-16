public enum GameStartEnvironment
{
    Editor,
    Player
}

public readonly struct GameStartInfo
{
    public GameStartEnvironment Environment { get; }
    public string TargetSceneName { get; }
    public bool IsShowLogo { get;}
    public bool CheckForUpdatesOnStartup { get; }
    public bool HasTargetScene => !string.IsNullOrEmpty(TargetSceneName);

    public GameStartInfo(string targetSceneName, bool isShowLogo, bool checkForUpdatesOnStartup)
    {
#if UNITY_EDITOR
        Environment = GameStartEnvironment.Editor;
#else
        Environment = GameStartEnvironment.Player;
#endif
        IsShowLogo = isShowLogo;
        CheckForUpdatesOnStartup = checkForUpdatesOnStartup;
        if (string.IsNullOrEmpty(targetSceneName))
        {
            TargetSceneName = null;
        }
        else
        {
            TargetSceneName = targetSceneName;
        }
    }
}

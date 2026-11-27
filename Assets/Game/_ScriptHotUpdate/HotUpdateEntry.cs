using Cysharp.Threading.Tasks;

public static class HotUpdateEntry
{
    private static GameStartInfo startInfo;

    public static void Init(GameStartInfo gameStartInfo)
    {
        startInfo = gameStartInfo;
        GameModule.Init();
    }

    public static async UniTask PrepareAsync()
    {
        await GameModule.PrepareAsync();
    }
    
    public static void ReadyRegisteredModules()
    {
        GameModule.ReadyRegisteredModules();
    }

    public static async UniTask EnterGame()
    {
        if (startInfo.HasTargetScene)
        {
            await Hub.Scene.LoadScene(startInfo.TargetSceneName);
            Hub.ScreenTransition.FadeOut(1.5f);
            return;
        }
        // Hub.View.ChangeView<MenuView_C>(() => Hub.ScreenTransition.FadeOut(1.5f));
        Hub.ScreenTransition.FadeOut(1.5f);
        //GameModule.StoryModule.Test();
    }

    public static void Quit()
    {
        GameModule.Quit();
    }
}

using System;
using Cysharp.Threading.Tasks;
using Sirenix.OdinInspector;
using UnityEngine;

public class FrameworkManager : MonoBehaviour
{
    [SerializeField]
    [LabelText("主摄像机")]
    private Camera mainCamera;

    [SerializeField]
    [LabelText("UI像机")]
    private Camera uiCamera;

    [Title("交互管理")]
    public InteractionModule interactionController;

    [Title("UI模块组件")]
    public UIModule uiController;
    public ViewModule viewController;
    public PersistentViewModule persistentViewController;
    public WindowModule windowController;
    public LoadingModule loadingController;
    public ScreenTransitionModule screenTransitionController;
    public NotificationModule notificationController;
    [LabelText("CG管理")]
    public CGModule cgController;

    [Title("")]
    public CoroutineRunner coroutineRunner;
    public AudioModule audioController;
    public UpdateModule updateController;

    [Title("")]
    [SerializeField, LabelText("框架运行时设置")]
    private FrameworkRuntimeSetting runtimeSetting;
    private GameStartupStateMachine startupStateMachine;
    private static FrameworkManager instance;
    private static string initFinishLoadScene;
    private static bool isFrameworkReady;
    public static Camera MainCamera { get { return instance.mainCamera; } }
    public static Camera UiCamera { get { return instance.uiCamera; } }
    public static FrameworkRuntimeSetting FrameworkSetting { get { return instance.runtimeSetting; } }
    public static LogLevel LogDisplay { get { return instance.runtimeSetting.logDisplay; } }
    public static bool IsFrameworkReady { get { return isFrameworkReady; } }
    public static bool IsSaveDisabled { get { return instance.runtimeSetting.isSaveDisabled; } }
    public static int ArchiveSlotCount { get { return Mathf.Max(1, instance.runtimeSetting.archiveSlotCount); } }
    public static bool IsShowLogo { get { return instance.runtimeSetting.isShowLogo; } }
    public static bool CheckForUpdatesOnStartup { get { return instance.runtimeSetting.checkForUpdatesOnStartup; } }

    private void Awake()
    {
        instance = this;
        DontDestroyOnLoad(gameObject);
        StartGameFlow().Forget();
    }

    private void OnApplicationQuit()
    {
        startupStateMachine?.Cancel();
        HotUpdateLoader.Quit();
        Hub.Quit();
    }

    private async UniTaskVoid StartGameFlow()
    {
        try 
        {
            startupStateMachine = new GameStartupStateMachine(this, CreateGameStartInfo());
            await startupStateMachine.Run();
        }
        catch (Exception e)
        {
            LogManager.LogError($"游戏启动失败: {e}");
        }
        finally
        {
            startupStateMachine = null;
        }
    }

    private GameStartInfo CreateGameStartInfo()
    {
        return new GameStartInfo(initFinishLoadScene, IsShowLogo, CheckForUpdatesOnStartup);
    }

    /// <summary>
    /// 设置加载完成后跳转的场景
    /// </summary>
    public static void SetInitFinishLoadScene(string sceneName)
    {
        initFinishLoadScene = sceneName;
    }

    /// <summary>
    /// 框架模块初始化完成
    /// </summary>
    internal static void MarkFrameworkReady()
    {
        isFrameworkReady = true;
    }
}

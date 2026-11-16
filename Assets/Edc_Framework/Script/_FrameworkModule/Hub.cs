using Cysharp.Threading.Tasks;
using UnityEngine;

public class Hub : IOCContainer<Hub>
{    
    public static IResourceOwnerFactory Resources{get{return resources;}}
    public static FrameworkConfigModule FrameworkConfig{get{return frameworkConfig;}}
    public static ArchiveModule Archive{get{return archive;}}
    public static CoroutineRunner Coroutine{get{return coroutine;}}
    public static GameSceneModule Scene{get{return scene;}}
    public static InputModule Input{get{return input;}}
    public static AudioModule Audio{get{return audio;}}
    public static UpdateModule Update{get{return update;}}
    public static AchievementModule Achievement{get{return achievement;}}
    public static RedDotTreeModule RedDotTree{get{return redDotTree;}}
    public static LocalizationModule Localization{get{return localization;}}
    public static InteractionModule Interaction{get{return interaction;}}
    
#region UI相关
    public static UIModule UI {get{return ui;}}
    public static ViewModule View{get{return view;}}
    public static PersistentViewModule PersistentView{get{return persistentView;}}
    public static WindowModule Window{get{return window;}}
    public static LoadingModule Loading{get{return loading;}}
    public static ScreenTransitionModule ScreenTransition{get{return screenTransition;}}
    public static NotificationModule Notification{get{return notification;}}
    public static CGModule CG{get{return cg;}}
#endregion
#region 第三方平台相关
    public static PlatformAchievementModule PlatformAchievement{get{return platformAchievement;}}

#endregion
    private static ResourcesModule resources;
    private static FrameworkConfigModule frameworkConfig;
    private static ArchiveModule archive;
    private static CoroutineRunner coroutine;
    private static GameSceneModule scene;
    private static InputModule input;
    private static AudioModule audio;
    private static UpdateModule update;
    private static AchievementModule achievement;
    private static RedDotTreeModule redDotTree;
    private static LocalizationModule localization;
    private static InteractionModule interaction;

    private static UIModule ui;
    private static ViewModule view;
    private static PersistentViewModule persistentView;
    private static WindowModule window;
    private static LoadingModule loading;
    private static ScreenTransitionModule screenTransition;
    private static NotificationModule notification;
    private static CGModule cg;

    private static PlatformAchievementModule platformAchievement;

    protected override void InitContainer(FrameworkManager framework)
    {
        ((IContainer)this).Register(out resources);
        ((IContainer)this).Register(out frameworkConfig);
        
        ((IContainer)this).Register(out archive);

        ((IContainer)this).Register(framework.coroutineRunner, out coroutine);
        ((IContainer)this).Register(framework.audioController, out audio);
        ((IContainer)this).Register(framework.updateController, out update);

        ((IContainer)this).Register(framework.interactionController, out interaction);
        ((IContainer)this).Register(framework.uiController, out ui);
        ((IContainer)this).Register(framework.viewController, out view);
        ((IContainer)this).Register(framework.persistentViewController, out persistentView);
        ((IContainer)this).Register(framework.windowController, out window);
        ((IContainer)this).Register(framework.loadingController, out loading);
        ((IContainer)this).Register(framework.screenTransitionController, out screenTransition);
        ((IContainer)this).Register(framework.notificationController, out notification);
        ((IContainer)this).Register(framework.cgController, out cg);

        ((IContainer)this).Register(out scene);
        ((IContainer)this).Register(out input);
        ((IContainer)this).Register(out achievement);
        ((IContainer)this).Register(out redDotTree);
        ((IContainer)this).Register(out localization);

        ((IContainer)this).Register(out platformAchievement);
    }
}

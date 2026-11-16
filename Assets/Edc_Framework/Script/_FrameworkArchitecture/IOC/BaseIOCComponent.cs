using System.Collections;
using System.Collections.Generic;
using ArchiveData;
using Cysharp.Threading.Tasks;
using UnityEngine;
public interface IIOCComponent 
{
    void Init();
    UniTask PrepareAsync();
    void Ready();
    void Uninstall();
}

public interface IGameQuit
{
    void OnGameQuit();
}

public class BaseIOCComponent<T> : BaseIOCComponent
where T : BaseGameArchive, new()
{
    protected T Data {get; private set;}
    protected override void Init()
    {
        base.Init();
        Data = GameArchive.GetData<T>();
    }

    protected override void Uninstall()
    {
        base.Uninstall();
        Data = null;
        GameArchive.ReleaseData<T>();
    }
}

public abstract class BaseIOCComponent : IIOCComponent
{
    void IIOCComponent.Init(){
        Init();
    }
    async UniTask IIOCComponent.PrepareAsync()
    {
        await PrepareAsync();
    }
    void IIOCComponent.Ready()
    {
        Ready();
    }
    void IIOCComponent.Uninstall(){
        Uninstall();
    }
    protected virtual void Init(){}
    protected virtual UniTask PrepareAsync(){return UniTask.CompletedTask;}
    protected virtual void Ready() {}
    protected virtual void Uninstall(){}
}

public class BaseMonoIOCComponent<T> : BaseMonoIOCComponent
where T : BaseGameArchive, new()
{
    protected T Data {get; private set;}
    protected override void Init()
    {
        base.Init();
        Data = GameArchive.GetData<T>();
    }

    protected override void Uninstall()
    {
        base.Uninstall();
        Data = null;
        GameArchive.ReleaseData<T>();
    }
}

public class BaseMonoIOCComponent : MonoBehaviour, IIOCComponent
{
    void IIOCComponent.Init(){
        Init();
    }
    async UniTask IIOCComponent.PrepareAsync()
    {
        await PrepareAsync();
    }
    void IIOCComponent.Ready()
    {
        Ready();
    }
    void IIOCComponent.Uninstall(){
        Uninstall();
    }
    protected virtual void Init(){}
    protected virtual UniTask PrepareAsync(){return UniTask.CompletedTask;}
    protected virtual void Ready() {}
    protected virtual void Uninstall(){}
}


using System.Collections.Generic;
public class AOTGenericReferences : UnityEngine.MonoBehaviour
{

	// {{ AOT assemblies
	public static readonly IReadOnlyList<string> PatchedAOTAssemblyList = new List<string>
	{
		"DOTween.dll",
		"EdcFramework.Runtime.dll",
		"System.Core.dll",
		"UniTask.dll",
		"UnityEngine.CoreModule.dll",
		"mscorlib.dll",
	};
	// }}

	// {{ constraint implement type
	// }} 

	// {{ AOT generic types
	// BaseUIControl<object>
	// BaseView<object>
	// BaseViewControl<object>
	// BaseWindowControl<object>
	// Cysharp.Threading.Tasks.CompilerServices.AsyncUniTask.<>c<GameModule.<InitContainer>d__9>
	// Cysharp.Threading.Tasks.CompilerServices.AsyncUniTask.<>c<HotUpdateEntry.<EnterGame>d__4>
	// Cysharp.Threading.Tasks.CompilerServices.AsyncUniTask.<>c<HotUpdateEntry.<Init>d__2>
	// Cysharp.Threading.Tasks.CompilerServices.AsyncUniTask<GameModule.<InitContainer>d__9>
	// Cysharp.Threading.Tasks.CompilerServices.AsyncUniTask<HotUpdateEntry.<EnterGame>d__4>
	// Cysharp.Threading.Tasks.CompilerServices.AsyncUniTask<HotUpdateEntry.<Init>d__2>
	// Cysharp.Threading.Tasks.ITaskPoolNode<object>
	// Cysharp.Threading.Tasks.UniTaskCompletionSourceCore<Cysharp.Threading.Tasks.AsyncUnit>
	// IOCContainer<object>
	// System.Action<int>
	// System.Action<object,int>
	// System.Action<object,object>
	// System.Action<object>
	// System.Collections.Generic.ArraySortHelper<object>
	// System.Collections.Generic.Comparer<object>
	// System.Collections.Generic.Dictionary.Enumerator<int,object>
	// System.Collections.Generic.Dictionary.Enumerator<object,int>
	// System.Collections.Generic.Dictionary.Enumerator<object,object>
	// System.Collections.Generic.Dictionary.KeyCollection.Enumerator<int,object>
	// System.Collections.Generic.Dictionary.KeyCollection.Enumerator<object,int>
	// System.Collections.Generic.Dictionary.KeyCollection.Enumerator<object,object>
	// System.Collections.Generic.Dictionary.KeyCollection<int,object>
	// System.Collections.Generic.Dictionary.KeyCollection<object,int>
	// System.Collections.Generic.Dictionary.KeyCollection<object,object>
	// System.Collections.Generic.Dictionary.ValueCollection.Enumerator<int,object>
	// System.Collections.Generic.Dictionary.ValueCollection.Enumerator<object,int>
	// System.Collections.Generic.Dictionary.ValueCollection.Enumerator<object,object>
	// System.Collections.Generic.Dictionary.ValueCollection<int,object>
	// System.Collections.Generic.Dictionary.ValueCollection<object,int>
	// System.Collections.Generic.Dictionary.ValueCollection<object,object>
	// System.Collections.Generic.Dictionary<int,object>
	// System.Collections.Generic.Dictionary<object,int>
	// System.Collections.Generic.Dictionary<object,object>
	// System.Collections.Generic.EqualityComparer<int>
	// System.Collections.Generic.EqualityComparer<object>
	// System.Collections.Generic.HashSet.Enumerator<int>
	// System.Collections.Generic.HashSet<int>
	// System.Collections.Generic.ICollection<System.Collections.Generic.KeyValuePair<int,object>>
	// System.Collections.Generic.ICollection<System.Collections.Generic.KeyValuePair<object,int>>
	// System.Collections.Generic.ICollection<System.Collections.Generic.KeyValuePair<object,object>>
	// System.Collections.Generic.ICollection<int>
	// System.Collections.Generic.ICollection<object>
	// System.Collections.Generic.IComparer<object>
	// System.Collections.Generic.IEnumerable<System.Collections.Generic.KeyValuePair<int,object>>
	// System.Collections.Generic.IEnumerable<System.Collections.Generic.KeyValuePair<object,int>>
	// System.Collections.Generic.IEnumerable<System.Collections.Generic.KeyValuePair<object,object>>
	// System.Collections.Generic.IEnumerable<int>
	// System.Collections.Generic.IEnumerable<object>
	// System.Collections.Generic.IEnumerator<System.Collections.Generic.KeyValuePair<int,object>>
	// System.Collections.Generic.IEnumerator<System.Collections.Generic.KeyValuePair<object,int>>
	// System.Collections.Generic.IEnumerator<System.Collections.Generic.KeyValuePair<object,object>>
	// System.Collections.Generic.IEnumerator<int>
	// System.Collections.Generic.IEnumerator<object>
	// System.Collections.Generic.IEqualityComparer<int>
	// System.Collections.Generic.IEqualityComparer<object>
	// System.Collections.Generic.IList<object>
	// System.Collections.Generic.KeyValuePair<int,object>
	// System.Collections.Generic.KeyValuePair<object,int>
	// System.Collections.Generic.KeyValuePair<object,object>
	// System.Collections.Generic.List.Enumerator<object>
	// System.Collections.Generic.List<object>
	// System.Collections.Generic.ObjectComparer<object>
	// System.Collections.Generic.ObjectEqualityComparer<int>
	// System.Collections.Generic.ObjectEqualityComparer<object>
	// System.Collections.ObjectModel.ReadOnlyCollection<object>
	// System.Comparison<object>
	// System.Func<int>
	// System.Predicate<int>
	// System.Predicate<object>
	// UnityEngine.Events.InvokableCall<float>
	// UnityEngine.Events.UnityAction<float>
	// UnityEngine.Events.UnityEvent<float>
	// ViewModule.<>c__DisplayClass11_0<object>
	// }}

	public void RefMethods()
	{
		// object BaseLabelConfigManager.Get<object>(string)
		// System.Void BaseUI_Model.RegisterData<object>(BaseIOCComponent)
		// System.Void BaseUI_Model.RegisterData<object>(BaseMonoIOCComponent)
		// System.Void Cysharp.Threading.Tasks.CompilerServices.AsyncUniTaskMethodBuilder.AwaitUnsafeOnCompleted<Cysharp.Threading.Tasks.UniTask.Awaiter,GameModule.<InitContainer>d__9>(Cysharp.Threading.Tasks.UniTask.Awaiter&,GameModule.<InitContainer>d__9&)
		// System.Void Cysharp.Threading.Tasks.CompilerServices.AsyncUniTaskMethodBuilder.AwaitUnsafeOnCompleted<Cysharp.Threading.Tasks.UniTask.Awaiter,HotUpdateEntry.<EnterGame>d__4>(Cysharp.Threading.Tasks.UniTask.Awaiter&,HotUpdateEntry.<EnterGame>d__4&)
		// System.Void Cysharp.Threading.Tasks.CompilerServices.AsyncUniTaskMethodBuilder.AwaitUnsafeOnCompleted<Cysharp.Threading.Tasks.UniTask.Awaiter,HotUpdateEntry.<Init>d__2>(Cysharp.Threading.Tasks.UniTask.Awaiter&,HotUpdateEntry.<Init>d__2&)
		// System.Void Cysharp.Threading.Tasks.CompilerServices.AsyncUniTaskMethodBuilder.Start<GameModule.<InitContainer>d__9>(GameModule.<InitContainer>d__9&)
		// System.Void Cysharp.Threading.Tasks.CompilerServices.AsyncUniTaskMethodBuilder.Start<HotUpdateEntry.<EnterGame>d__4>(HotUpdateEntry.<EnterGame>d__4&)
		// System.Void Cysharp.Threading.Tasks.CompilerServices.AsyncUniTaskMethodBuilder.Start<HotUpdateEntry.<Init>d__2>(HotUpdateEntry.<Init>d__2&)
		// System.Void Cysharp.Threading.Tasks.CompilerServices.AsyncUniTaskMethodBuilder.Start<ViewModule.<OpenViewAsync>d__18<object>>(ViewModule.<OpenViewAsync>d__18<object>&)
		// System.Void Cysharp.Threading.Tasks.CompilerServices.AsyncUniTaskMethodBuilder.Start<WindowModule.<OpenWindowAsync>d__10<object>>(WindowModule.<OpenWindowAsync>d__10<object>&)
		// object DG.Tweening.TweenSettingsExtensions.SetDelay<object>(object,float)
		// object ILabelResourceSet.GetLabelAsset<object>(string,string)
		// object UnityEngine.GameObject.GetComponent<object>()
		// object UnityEngine.Object.Instantiate<object>(object,UnityEngine.Transform)
		// object UnityEngine.Object.Instantiate<object>(object,UnityEngine.Transform,bool)
		// System.Void ViewModule.ChangeView<object>()
		// System.Void ViewModule.ChangeView<object>(System.Action)
		// bool ViewModule.CheckCurrentView<object>()
		// System.Void ViewModule.OpenView<object>(System.Action)
		// Cysharp.Threading.Tasks.UniTask ViewModule.OpenViewAsync<object>(System.Action)
		// System.Void WindowModule.OpenWindow<object>(System.Action<object>)
		// Cysharp.Threading.Tasks.UniTask WindowModule.OpenWindowAsync<object>(System.Action<object>)
	}
}

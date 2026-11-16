using System.Collections;
using System.Collections.Generic;
using System.Threading;
using Cysharp.Threading.Tasks;
using UnityEngine;

public class UpdateResourcesState : BaseState<GameStartupStateId>
{
    protected override UniTask OnExecuteAsync(CancellationToken cancellationToken)
    {
        throw new System.NotImplementedException();
    }

    protected override StateTransition<GameStartupStateId> OnGetTransition()
    {
        return To(GameStartupStateId.LoadHotUpdateAssembly);
    }
}

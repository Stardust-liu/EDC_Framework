using System.Collections;
using System.Collections.Generic;
using Sirenix.OdinInspector;
using UnityEngine;

[NodeTint(0.4f, 0.25f, 0.25f)]
[CreateNodeMenu("EDC Framework/RedDotTree/根节点")]
public class RedDotTree_RootNode : RedDotTree_BranchNode
{
    public override bool IshavelastNode{ get {return false;}}
    public override string GetNodeTitle()
    {
        return "根节点";
    }
}

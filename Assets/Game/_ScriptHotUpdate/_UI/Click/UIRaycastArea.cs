using UnityEngine;
using UnityEngine.UI;

[AddComponentMenu("UI/Raycast Area")]
[RequireComponent(typeof(CanvasRenderer))]
public sealed class UIRaycastArea : Graphic
{
    // Keep raycast registration without rebuilding rendering data.
    public override void SetMaterialDirty()
    {
    }

    public override void SetVerticesDirty()
    {
    }

    protected override void OnPopulateMesh(VertexHelper vertexHelper)
    {
        vertexHelper.Clear();
    }
}

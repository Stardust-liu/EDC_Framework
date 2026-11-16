public abstract class ActionNode : BaseNode
{
    [Input(ShowBackingValue.Never, ConnectionType.Multiple, TypeConstraint.Inherited)]
    public ActionNode previousNode;

    public abstract void InvokeNode();
}

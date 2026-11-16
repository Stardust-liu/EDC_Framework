using System;
using System.Collections.Generic;
using System.Reflection;
using XNode;

public abstract class BaseNode : Node
{
    public abstract string GetNodeTitle();

    protected override void Init()
    {
        base.Init();
        RefreshNodeReferences();
    }

    public override void OnCreateConnection(NodePort from, NodePort to)
    {
        base.OnCreateConnection(from, to);
        if (from.node == this) RefreshNodeReference(from);
        if (to.node == this) RefreshNodeReference(to);
    }

    public override void OnRemoveConnection(NodePort port)
    {
        base.OnRemoveConnection(port);
        RefreshNodeReference(port);
    }

    /// <summary>Refresh cached node references from the current port connections.</summary>
    public void RefreshNodeReferences()
    {
        foreach (NodePort port in Ports)
        {
            RefreshNodeReference(port);
        }
    }

    private void RefreshNodeReference(NodePort port)
    {
        if (port == null || port.node != this) return;

        FieldInfo field = FindPortField(port.fieldName);
        if (field == null || field.IsInitOnly) return;

        Type fieldType = field.FieldType;
        bool isArray = fieldType.IsArray;
        if (isArray && fieldType.GetArrayRank() != 1) return;

        Type nodeType = isArray ? fieldType.GetElementType() : fieldType;
        if (!typeof(Node).IsAssignableFrom(nodeType)) return;

        List<Node> connectedNodes = new List<Node>();
        foreach (NodePort connection in port.GetConnections())
        {
            Node connectedNode = connection.node;
            if (connectedNode != null && nodeType.IsInstanceOfType(connectedNode))
            {
                connectedNodes.Add(connectedNode);
            }
        }

        if (isArray)
        {
            Array nodes = Array.CreateInstance(nodeType, connectedNodes.Count);
            for (int i = 0; i < connectedNodes.Count; i++)
            {
                nodes.SetValue(connectedNodes[i], i);
            }
            field.SetValue(this, nodes);
        }
        else
        {
            field.SetValue(this, connectedNodes.Count > 0 ? connectedNodes[0] : null);
        }
    }

    private FieldInfo FindPortField(string fieldName)
    {
        Type type = GetType();
        while (type != null && type != typeof(Node))
        {
            FieldInfo field = type.GetField(fieldName,
                BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly);
            if (field != null) return field;
            type = type.BaseType;
        }
        return null;
    }
}

using TMPro;
using UnityEngine;
using UnityEngine.UI;

[ExecuteAlways]
[DisallowMultipleComponent]
[RequireComponent(typeof(RectTransform))]
public sealed class TMPTextEndMarker : MonoBehaviour
{
    public TMP_Text targetText;

    public Vector2 offset = new(8f, 0f);

    private RectTransform markerRect;
    private Graphic markerGraphic;
    private int lastMaxVisibleCharacters = -1;
    private bool isDirty = true;

    private void Awake()
    {
        CacheReferences();
    }

    private void OnEnable()
    {
        CacheReferences();
        TMPro_EventManager.TEXT_CHANGED_EVENT.Add(OnTextChanged);
        Canvas.willRenderCanvases += RefreshIfNeeded;
        MarkDirty();
    }

    private void OnDisable()
    {
        TMPro_EventManager.TEXT_CHANGED_EVENT.Remove(OnTextChanged);
        Canvas.willRenderCanvases -= RefreshIfNeeded;
    }

    private void LateUpdate()
    {
        if (targetText == null)
        {
            CacheReferences();
        }

        if (targetText == null)
        {
            return;
        }

        if (targetText.havePropertiesChanged ||
            targetText.maxVisibleCharacters != lastMaxVisibleCharacters)
        {
            MarkDirty();
        }
    }

    private void OnValidate()
    {
        CacheReferences();
        MarkDirty();
        RefreshIfNeeded();
    }

    private void OnTransformParentChanged()
    {
        CacheReferences();
        MarkDirty();
    }

    private void OnTextChanged(Object changedObject)
    {
        if (changedObject == targetText)
        {
            MarkDirty();
        }
    }

    private void CacheReferences()
    {
        markerRect ??= transform as RectTransform;
        markerGraphic ??= GetComponent<Graphic>();

        if (targetText == null)
        {
            targetText = GetComponentInParent<TMP_Text>();
        }
    }

    private void MarkDirty()
    {
        isDirty = true;
    }

    private void RefreshIfNeeded()
    {
        if (!isActiveAndEnabled || !isDirty || targetText == null)
        {
            return;
        }

        isDirty = false;
        lastMaxVisibleCharacters = targetText.maxVisibleCharacters;
        targetText.ForceMeshUpdate();

        TMP_TextInfo textInfo = targetText.textInfo;
        int characterIndex = Mathf.Min(
            textInfo.characterCount,
            targetText.maxVisibleCharacters
        ) - 1;

        while (characterIndex >= 0 &&
               !textInfo.characterInfo[characterIndex].isVisible)
        {
            characterIndex--;
        }

        if (characterIndex < 0)
        {
            SetMarkerVisible(false);
            return;
        }

        TMP_CharacterInfo character = textInfo.characterInfo[characterIndex];
        Vector3 textLocalPosition = new(
            character.topRight.x + offset.x,
            (character.ascender + character.descender) * 0.5f + offset.y,
            0f
        );

        Transform markerParent = markerRect.parent;
        Vector3 worldPosition = targetText.rectTransform.TransformPoint(textLocalPosition);
        Vector3 markerLocalPosition = markerParent.InverseTransformPoint(worldPosition);

        // Place the marker's left edge after the last glyph, regardless of its pivot.
        markerLocalPosition.x += markerRect.rect.width * markerRect.pivot.x;
        markerLocalPosition.y += markerRect.rect.height * (markerRect.pivot.y - 0.5f);
        markerRect.localPosition = markerLocalPosition;

        SetMarkerVisible(true);
    }

    private void SetMarkerVisible(bool isVisible)
    {
        if (markerGraphic != null)
        {
            markerGraphic.enabled = isVisible;
        }
    }
}

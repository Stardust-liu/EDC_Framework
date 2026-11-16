using System;
using System.Collections;
using TMPro;
using UnityEngine;

public class Typewriter : MonoBehaviour
{
    private float displaySpeed = -1;
    [SerializeField]
    private TextMeshProUGUI contentText;
    private WaitForSeconds waitForSeconds;
    private Coroutine typeWriterEffect;

    public void SetContentText(TextMeshProUGUI text)
    {
        contentText = text;
    }

    /// <summary>
    /// 按完整内容排版，再逐字显示文字。速度参数为每个字符的间隔秒数。
    /// </summary>
    public void StartTypeWriterEffect(string content, float _displaySpeed, Action callBack = null)
    {
        StopTypeWriterEffect();
        content ??= string.Empty;

        if (contentText == null)
        {
            callBack?.Invoke();
            return;
        }

        contentText.text = content;
        contentText.maxVisibleCharacters = 0;
        contentText.useMaxVisibleDescender = false;
        contentText.ForceMeshUpdate();

        int characterCount = contentText.textInfo.characterCount;
        if (characterCount <= 1)
        {
            contentText.maxVisibleCharacters = int.MaxValue;
            callBack?.Invoke();
            return;
        }

        _displaySpeed = Mathf.Max(0f, _displaySpeed);
        if (displaySpeed != _displaySpeed)
        {
            displaySpeed = _displaySpeed;
            waitForSeconds = new WaitForSeconds(displaySpeed);
        }

        contentText.maxVisibleCharacters = 1;
        typeWriterEffect = StartCoroutine(TypeWriterEffect(characterCount, waitForSeconds, callBack));
    }

    /// <summary>
    /// 停止输出文字
    /// </summary>
    public void StopTypeWriterEffect(Action callBack = null)
    {
        if (typeWriterEffect != null)
        {
            StopCoroutine(typeWriterEffect);
            typeWriterEffect = null;
            callBack?.Invoke();
        }
    }

    /// <summary>
    /// 显示所有文字内容
    /// </summary>
    public void DisplayAllContent(string _content)
    {
        StopTypeWriterEffect();
        if (contentText != null)
        {
            contentText.text = _content ?? string.Empty;
            contentText.maxVisibleCharacters = int.MaxValue;
        }
    }

    /// <summary>
    /// 是否正在进行文字输出
    /// </summary>
    public bool IsTypeWriterEffectRunning()
    {
        return typeWriterEffect != null;
    }


   /// <summary>
   /// 文字输出效果
   /// </summary>
    private IEnumerator TypeWriterEffect(int characterCount, WaitForSeconds displaySpeed, Action callBack = null)
    {
        while (contentText.maxVisibleCharacters < characterCount)
        {
            yield return displaySpeed;
            contentText.maxVisibleCharacters++;
        }

        contentText.maxVisibleCharacters = int.MaxValue;
        typeWriterEffect = null;
        callBack?.Invoke();
    }
}

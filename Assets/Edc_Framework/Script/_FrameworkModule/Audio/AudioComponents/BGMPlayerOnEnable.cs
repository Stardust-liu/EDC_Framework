using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class BGMPlayerOnEnable : MonoBehaviour
{
    public string assetsPath;
    [Min(0f)]
    public float delaySeconds;
    [SerializeField]
    private bool stopWhenHidden = false;

    private Coroutine playCoroutine;
    private BaseUI ownerUI;
    private bool playbackRequested;

    private void Awake()
    {
        ownerUI = GetComponentInParent<BaseUI>();
    }

    private void OnEnable()
    {
        SubscribeToUI();
        StartPlayback();
    }

    private void StartPlayback()
    {
        if (playbackRequested)
        {
            return;
        }

        playbackRequested = true;
        if (delaySeconds <= 0f)
        {
            PlayBGM();
            return;
        }

        playCoroutine = StartCoroutine(PlayAfterDelay());
    }

    private void OnDisable()
    {
        UnsubscribeFromUI();
        CancelDelayedPlayback();
        if (stopWhenHidden)
        {
            StopBGM();
        }
    }

    private void CancelDelayedPlayback()
    {
        if (playCoroutine == null)
        {
            return;
        }

        StopCoroutine(playCoroutine);
        playCoroutine = null;
        playbackRequested = false;
    }

    private IEnumerator PlayAfterDelay()
    {
        yield return new WaitForSeconds(delaySeconds);
        playCoroutine = null;

        if (FrameworkManager.IsFrameworkReady)
        {
            PlayBGM();
        }
    }

    private void PlayBGM()
    {
        Hub.Audio.PlaySoundBg(assetsPath);
    }

    private void StopBGM()
    {
        if (!playbackRequested)
        {
            return;
        }

        playbackRequested = false;
        if (FrameworkManager.IsFrameworkReady && Hub.Audio != null)
        {
            Hub.Audio.StopSoundBg();
        }
    }

    private void SubscribeToUI()
    {
        if (ownerUI == null)
        {
            ownerUI = GetComponentInParent<BaseUI>();
        }
        if (ownerUI == null)
        {
            return;
        }

        ownerUI.ShowStarted -= StartPlayback;
        ownerUI.HideStarted -= OnOwnerUIHidden;
        ownerUI.ShowStarted += StartPlayback;
        ownerUI.HideStarted += OnOwnerUIHidden;
    }

    private void UnsubscribeFromUI()
    {
        if (ownerUI == null)
        {
            return;
        }

        ownerUI.ShowStarted -= StartPlayback;
        ownerUI.HideStarted -= OnOwnerUIHidden;
    }

    private void OnOwnerUIHidden()
    {
        CancelDelayedPlayback();
        if (stopWhenHidden)
        {
            StopBGM();
        }
    }
}

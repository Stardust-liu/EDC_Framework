using System;
using System.Collections.Generic;
using System.IO;
using System.Text.RegularExpressions;
using UnityEditor;
using UnityEngine;

public class TextureResources : AssetPostprocessor
{
    private HashSet<string> postprocessorRangePath = new()
    {
        "Assets/Game",
        "Assets/DemoExample"
    };


    private void OnPreprocessTexture()
    {
        var isNeedPostprocess = false;
        foreach (var path in postprocessorRangePath)
        {
            if (assetPath.StartsWith(path + "/", StringComparison.Ordinal))
            {
                isNeedPostprocess = true;
                break;
            }
        }

        if (!isNeedPostprocess)
        {
            return;
        }

        var assetName = Path.GetFileNameWithoutExtension(assetPath);
        var suffixIndex = assetName.LastIndexOf('_');
        var suffixName = suffixIndex >= 0
            ? assetName.Substring(suffixIndex)
            : string.Empty;

        var textureImporter = (TextureImporter)assetImporter;
        textureImporter.textureType = SetTextureType(suffixName);
    }
    /// <summary>
    /// 设置图片种类
    /// </summary>
    private TextureImporterType SetTextureType(string suffixName)
    {
        switch (suffixName)
        {
            case "_NM":
                return TextureImporterType.NormalMap;
            default:
                return TextureImporterType.Sprite;
        }
    }
}

#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

/// <summary>接收本地模型流水线的产物，配置 URP 材质并创建保留零件层级的预制体。</summary>
[InitializeOnLoad]
public static class ModelPipelineImporter
{
    [Serializable]
    private sealed class ImportRequest
    {
        public string id;
        public string name;
        public string assetFolder;
        public int target;
        public int triangles;
        public string mode;
        public bool hasAnimation;
        public string coordinateSystem;
        public float[] expectedUnitySize;
        public OriginalMaterial[] materials;
    }

    [Serializable]
    private sealed class OriginalMaterial
    {
        public string name;
        public string key;
        public float[] baseColor;
        public float metallic;
        public float smoothness;
        public float[] emission;
        public float emissionStrength;
        public bool doubleSided;
        public bool transparent;
        public bool alphaClip;
        public float alphaCutoff;
        public float normalStrength;
        public string basecolorTexture;
        public string normalTexture;
        public string emissionTexture;
    }

    [Serializable]
    private sealed class ImportResult
    {
        public bool success;
        public string message;
        public string prefab;
        public int unityTriangles;
        public int materialCount;
        public int rendererCount;
        public Vector3 boundsSize;
        public Vector3 rootRotation;
        public Vector3 rootScale;
    }

    private static readonly string ProjectRoot = Path.GetFullPath(Path.Combine(Application.dataPath, ".."));
    private static readonly string WorkDirectory = Path.Combine(ProjectRoot, "Temp", "ModelPipeline");
    private static double nextPoll;

    static ModelPipelineImporter()
    {
        EditorApplication.update += Poll;
    }

    private static void Poll()
    {
        if (EditorApplication.timeSinceStartup < nextPoll)
        {
            return;
        }

        nextPoll = EditorApplication.timeSinceStartup + 2;
        Directory.CreateDirectory(WorkDirectory);
        File.WriteAllText(Path.Combine(WorkDirectory, "unity-heartbeat.json"), "{\"version\":5}");
        var requestDirectory = Path.Combine(WorkDirectory, "imports");
        if (!Directory.Exists(requestDirectory) || EditorApplication.isCompiling ||
            EditorApplication.isUpdating || EditorApplication.isPlayingOrWillChangePlaymode || BuildPipeline.isBuildingPlayer)
        {
            return;
        }

        foreach (var path in Directory.GetFiles(requestDirectory, "*.request.json"))
        {
            var resultPath = path.Replace(".request.json", ".result.json");
            if (File.Exists(resultPath))
            {
                continue;
            }

            ImportResult result;
            try
            {
                var request = JsonUtility.FromJson<ImportRequest>(File.ReadAllText(path));
                result = Import(request);
            }
            catch (Exception exception)
            {
                result = new ImportResult { success = false, message = "Unity 导入失败。" + exception.Message };
                Debug.LogException(exception);
            }

            var temporaryResultPath = resultPath + ".tmp";
            File.WriteAllText(temporaryResultPath, JsonUtility.ToJson(result, true));
            File.Move(temporaryResultPath, resultPath);
        }
    }

    private static ImportResult Import(ImportRequest request)
    {
        const string allowedFolder = "Assets/Game/_Project/ModelPipeline/";
        if (request == null || string.IsNullOrEmpty(request.assetFolder) ||
            !request.assetFolder.StartsWith(allowedFolder, StringComparison.Ordinal) ||
            request.assetFolder.Contains("..") || request.assetFolder.Contains("\\"))
        {
            throw new InvalidOperationException("模型产物目录无效。");
        }

        AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
        var folder = request.assetFolder;
        var modelPath = folder + "/model.fbx";
        var importer = AssetImporter.GetAtPath(modelPath) as ModelImporter;
        if (importer == null)
        {
            throw new InvalidOperationException("FBX 尚未导入。");
        }

        var original = request.mode == "original";
        importer.materialImportMode = original ? ModelImporterMaterialImportMode.ImportStandard : ModelImporterMaterialImportMode.None;
        importer.importNormals = ModelImporterNormals.Import;
        importer.importTangents = ModelImporterTangents.CalculateMikk;
        importer.importAnimation = original && request.hasAnimation;
        ConfigureCoordinates(importer);

        var shader = Shader.Find("Universal Render Pipeline/Lit");
        if (shader == null)
        {
            throw new InvalidOperationException("未找到 URP/Lit Shader。");
        }

        Material material = null;
        Dictionary<string, Material> originalMaterials = null;
        if (original)
        {
            originalMaterials = CreateOriginalMaterials(folder, request.materials, shader);
            foreach (var pair in originalMaterials)
            {
                importer.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), pair.Key), pair.Value);
            }
        }
        importer.SaveAndReimport();

        if (!original)
        {
            var materialPath = folder + "/Building.mat";
            material = AssetDatabase.LoadAssetAtPath<Material>(materialPath);
            if (material == null)
            {
                material = new Material(shader);
                AssetDatabase.CreateAsset(material, materialPath);
            }
            material.SetTexture("_BaseMap", LoadTexture(folder + "/basecolor.png", false, true));
            material.SetTexture("_BumpMap", LoadTexture(folder + "/normal.png", true, false));
            material.SetTexture("_OcclusionMap", LoadTexture(folder + "/ao.png", false, false));
            material.SetTexture("_MetallicGlossMap", LoadTexture(folder + "/metallic.png", false, false));
            material.SetFloat("_Smoothness", 1);
            material.SetFloat("_SmoothnessTextureChannel", 0);
            material.EnableKeyword("_NORMALMAP");
            material.EnableKeyword("_OCCLUSIONMAP");
            material.EnableKeyword("_METALLICSPECGLOSSMAP");
            EditorUtility.SetDirty(material);
        }

        var model = AssetDatabase.LoadAssetAtPath<GameObject>(modelPath);
        if (model == null)
        {
            throw new InvalidOperationException("无法读取模型对象。");
        }

        var importedInstance = UnityEngine.Object.Instantiate(model);
        var instance = importedInstance;
        if (request.coordinateSystem == "blender-z-up-v1")
        {
            instance = new GameObject(request.name);
            importedInstance.name = model.name;
            importedInstance.transform.SetParent(instance.transform, false);
        }
        try
        {
            instance.name = request.name;
            var triangles = 0;
            foreach (var renderer in instance.GetComponentsInChildren<Renderer>(true))
            {
                var mesh = renderer is SkinnedMeshRenderer skinned ? skinned.sharedMesh : renderer.GetComponent<MeshFilter>()?.sharedMesh;
                if (mesh == null)
                {
                    continue;
                }

                for (var index = 0; index < mesh.subMeshCount; index++)
                {
                    triangles += (int)mesh.GetIndexCount(index) / 3;
                }
            }

            if (!original && triangles > request.target)
            {
                throw new InvalidOperationException($"Unity 导入后为 {triangles} 面，超过 {request.target} 面预算。");
            }

            foreach (var renderer in instance.GetComponentsInChildren<Renderer>(true))
            {
                var materials = renderer.sharedMaterials;
                for (var index = 0; index < materials.Length; index++)
                {
                    if (!original)
                    {
                        materials[index] = material;
                    }
                    else if (materials[index] == null)
                    {
                        throw new InvalidOperationException($"原精度模型的材质未映射：{renderer.name}，槽位 {index}。");
                    }
                    else if (originalMaterials.Count > 0 && !originalMaterials.ContainsValue(materials[index]))
                    {
                        throw new InvalidOperationException($"原精度模型的材质未映射：{renderer.name} / {materials[index].name}。");
                    }
                }

                renderer.sharedMaterials = materials;
            }

            var renderers = instance.GetComponentsInChildren<Renderer>(true);
            var bounds = new Bounds();
            var hasBounds = false;
            foreach (var renderer in renderers)
            {
                if (!hasBounds) { bounds = renderer.bounds; hasBounds = true; }
                else bounds.Encapsulate(renderer.bounds);
            }
            var expected = request.expectedUnitySize;
            if (request.coordinateSystem == "blender-z-up-v1" && expected != null && expected.Length == 3)
            {
                var wanted = new Vector3(expected[0], expected[1], expected[2]);
                var tolerance = Mathf.Max(0.02f, wanted.magnitude * 0.002f);
                if (!hasBounds || (bounds.size - wanted).magnitude > tolerance)
                    throw new InvalidOperationException($"导入坐标或尺寸不匹配：Unity {bounds.size:F3}，预期 {wanted:F3}。");
            }
            var prefabPath = folder + "/" + request.name + ".prefab";
            var prefab = PrefabUtility.SaveAsPrefabAsset(instance, prefabPath);
            AssetDatabase.SaveAssets();
            if (request.coordinateSystem == "blender-z-up-v1")
            {
                try { SaveUnityPreview(instance, bounds, request.id); }
                catch (Exception exception) { Debug.LogWarning("模型导入成功，Unity 预览生成失败：" + exception.Message); }
            }
            EditorGUIUtility.PingObject(prefab);
            Debug.Log($"模型流水线已导入 {prefabPath}，{triangles} 个三角面。");
            return new ImportResult { success = true, message = original ? "原精度模型、材质和预制体已导入 Unity。" : "材质和预制体已导入 Unity。", prefab = prefabPath,
                unityTriangles = triangles, materialCount = original ? originalMaterials.Count : 1,
                rendererCount = renderers.Length, boundsSize = bounds.size,
                rootRotation = instance.transform.localEulerAngles, rootScale = instance.transform.localScale };
        }
        finally
        {
            UnityEngine.Object.DestroyImmediate(instance);
        }
    }

    internal static void ConfigureCoordinates(ModelImporter importer)
    {
        var manifest = Path.Combine(ProjectRoot, Path.GetDirectoryName(importer.assetPath) ?? "", "pipeline.json");
        if (!File.Exists(manifest)) return;
        var request = JsonUtility.FromJson<ImportRequest>(File.ReadAllText(manifest));
        if (request == null || request.coordinateSystem != "blender-z-up-v1") return;
        importer.bakeAxisConversion = true;
        importer.useFileScale = true;
        importer.useFileUnits = true;
        importer.globalScale = 1;
        importer.preserveHierarchy = true;
    }

    private static void SaveUnityPreview(GameObject instance, Bounds bounds, string jobId)
    {
        var preview = new PreviewRenderUtility();
        Texture2D texture = null;
        try
        {
            preview.AddSingleGO(UnityEngine.Object.Instantiate(instance));
            var camera = preview.camera;
            var distance = Mathf.Max(bounds.size.magnitude, 1) * 1.4f;
            camera.transform.position = bounds.center + new Vector3(1, 0.6f, -1).normalized * distance;
            camera.transform.LookAt(bounds.center);
            camera.fieldOfView = 35;
            camera.nearClipPlane = Mathf.Max(distance * 0.001f, 0.001f);
            camera.farClipPlane = distance * 5;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(0.09f, 0.12f, 0.14f, 1);
            preview.lights[0].intensity = 1.2f;
            preview.lights[0].transform.rotation = Quaternion.Euler(40, -35, 0);
            preview.lights[1].intensity = 0.7f;
            preview.lights[1].transform.rotation = Quaternion.Euler(30, 140, 0);
            preview.ambientColor = new Color(0.3f, 0.3f, 0.3f, 1);
            preview.BeginStaticPreview(new Rect(0, 0, 900, 900));
            preview.Render(true);
            texture = preview.EndStaticPreview();
            File.WriteAllBytes(Path.Combine(WorkDirectory, "imports", jobId + ".preview.png"), texture.EncodeToPNG());
        }
        finally
        {
            if (texture != null) UnityEngine.Object.DestroyImmediate(texture);
            preview.Cleanup();
        }
    }

    internal static bool IsOriginalModel(string path, out bool hasAnimation)
    {
        hasAnimation = false;
        var manifest = Path.Combine(ProjectRoot, Path.GetDirectoryName(path) ?? "", "pipeline.json");
        if (!File.Exists(manifest)) return false;
        var request = JsonUtility.FromJson<ImportRequest>(File.ReadAllText(manifest));
        hasAnimation = request != null && request.hasAnimation;
        return request != null && request.mode == "original";
    }

    private static Dictionary<string, Material> CreateOriginalMaterials(string folder, OriginalMaterial[] descriptions, Shader shader)
    {
        var result = new Dictionary<string, Material>(StringComparer.Ordinal);
        var directory = folder + "/Materials";
        if (!AssetDatabase.IsValidFolder(directory)) AssetDatabase.CreateFolder(folder, "Materials");
        foreach (var source in descriptions ?? Array.Empty<OriginalMaterial>())
        {
            if (string.IsNullOrEmpty(source.key) || source.key.IndexOfAny(new[] { '/', '\\', '.' }) >= 0)
                throw new InvalidOperationException("材质标识无效。");
            var path = directory + "/" + source.key + ".mat";
            var material = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (material == null)
            {
                material = new Material(shader);
                AssetDatabase.CreateAsset(material, path);
            }
            material.name = source.key;
            material.SetColor("_BaseColor", LinearColor(source.baseColor));
            material.SetFloat("_Metallic", source.metallic);
            material.SetFloat("_Smoothness", source.smoothness);
            material.SetFloat("_Cull", source.doubleSided ? 0 : 2);
            material.SetFloat("_AlphaClip", source.alphaClip ? 1 : 0);
            material.SetFloat("_Cutoff", source.alphaCutoff);
            if (source.alphaClip) material.EnableKeyword("_ALPHATEST_ON");
            if (source.transparent)
            {
                material.SetFloat("_Surface", 1);
                material.SetFloat("_SrcBlend", (float)UnityEngine.Rendering.BlendMode.SrcAlpha);
                material.SetFloat("_DstBlend", (float)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
                material.SetFloat("_ZWrite", 0);
                material.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
                material.SetOverrideTag("RenderType", "Transparent");
                material.renderQueue = (int)UnityEngine.Rendering.RenderQueue.Transparent;
            }
            else if (source.alphaClip)
            {
                material.SetOverrideTag("RenderType", "TransparentCutout");
                material.renderQueue = (int)UnityEngine.Rendering.RenderQueue.AlphaTest;
            }
            SetOriginalTexture(material, folder, source.basecolorTexture, "_BaseMap", false, true);
            SetOriginalTexture(material, folder, source.normalTexture, "_BumpMap", true, false);
            material.SetFloat("_BumpScale", source.normalStrength);
            if (!string.IsNullOrEmpty(source.normalTexture)) material.EnableKeyword("_NORMALMAP");
            SetOriginalTexture(material, folder, source.emissionTexture, "_EmissionMap", false, true);
            if (source.emissionStrength > 0)
            {
                var emission = source.emission;
                if (emission != null && emission.Length >= 3)
                    material.SetColor("_EmissionColor", (new Color(emission[0], emission[1], emission[2]) * source.emissionStrength).gamma);
                material.EnableKeyword("_EMISSION");
            }
            EditorUtility.SetDirty(material);
            result.Add(source.key, material);
        }
        AssetDatabase.SaveAssets();
        return result;
    }

    private static Color LinearColor(float[] values)
    {
        if (values == null || values.Length < 3) return Color.white;
        return new Color(values[0], values[1], values[2], values.Length > 3 ? values[3] : 1).gamma;
    }

    private static void SetOriginalTexture(Material material, string folder, string name, string property, bool normal, bool srgb)
    {
        if (string.IsNullOrEmpty(name)) return;
        if (Path.GetFileName(name) != name) throw new InvalidOperationException("贴图文件名无效。");
        material.SetTexture(property, LoadTexture(folder + "/" + name, normal, srgb));
    }

    private static Texture2D LoadTexture(string path, bool normal, bool srgb)
    {
        var importer = AssetImporter.GetAtPath(path) as TextureImporter;
        if (importer == null)
        {
            throw new InvalidOperationException("贴图尚未导入。" + path);
        }

        var expectedType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
        if (importer.textureType != expectedType || importer.sRGBTexture != srgb ||
            importer.alphaSource != TextureImporterAlphaSource.FromInput)
        {
            importer.textureType = expectedType;
            importer.sRGBTexture = srgb;
            importer.alphaSource = TextureImporterAlphaSource.FromInput;
            importer.SaveAndReimport();
        }

        var importedTexture = (TextureImporter)AssetImporter.GetAtPath(path);
        if (importedTexture.textureType != expectedType || importedTexture.sRGBTexture != srgb)
        {
            throw new InvalidOperationException("贴图设置被其他导入规则覆盖。" + path);
        }

        return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
    }
}

/// <summary>在首次导入时配置贴图和 FBX，避免 Unity 提前创建材质而弹出法线贴图修复提示。</summary>
public sealed class ModelPipelineAssetPostprocessor : AssetPostprocessor
{
    private const string OutputFolder = "Assets/Game/_Project/ModelPipeline/";

    public override int GetPostprocessOrder()
    {
        return 100;
    }

    private void OnPreprocessTexture()
    {
        if (!assetPath.StartsWith(OutputFolder, StringComparison.Ordinal))
        {
            return;
        }

        var importer = (TextureImporter)assetImporter;
        var fileName = Path.GetFileName(assetPath);
        importer.textureType = fileName.EndsWith("normal.png", StringComparison.Ordinal) ? TextureImporterType.NormalMap : TextureImporterType.Default;
        importer.sRGBTexture = fileName.EndsWith("basecolor.png", StringComparison.Ordinal) || fileName.EndsWith("emission.png", StringComparison.Ordinal);
        importer.alphaSource = TextureImporterAlphaSource.FromInput;
    }

    private void OnPreprocessModel()
    {
        if (!assetPath.StartsWith(OutputFolder, StringComparison.Ordinal))
        {
            return;
        }

        var importer = (ModelImporter)assetImporter;
        var original = ModelPipelineImporter.IsOriginalModel(assetPath, out var hasAnimation);
        importer.materialImportMode = original ? ModelImporterMaterialImportMode.ImportStandard : ModelImporterMaterialImportMode.None;
        importer.importNormals = ModelImporterNormals.Import;
        importer.importTangents = ModelImporterTangents.CalculateMikk;
        importer.importAnimation = original && hasAnimation;
        ModelPipelineImporter.ConfigureCoordinates(importer);
    }
}
#endif

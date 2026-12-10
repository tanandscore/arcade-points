#if UNITY_EDITOR
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

public static class BuildWeb
{
    // The game finds shaders by name at run time, so the build would drop them. Pin them (and every glTFast shader) into the build.
    static void KeepShaders()
    {
        var wanted = new System.Collections.Generic.List<Shader>();
        foreach (var n in new[] { "Universal Render Pipeline/Lit", "Universal Render Pipeline/Unlit", "Universal Render Pipeline/Simple Lit", "Universal Render Pipeline/Particles/Unlit", "Universal Render Pipeline/Particles/Lit", "Skybox/Procedural", "Skybox/Panoramic", "Sprites/Default", "Hidden/Universal Render Pipeline/Blit", "Hidden/Universal Render Pipeline/UberPost", "Hidden/Universal Render Pipeline/Bloom", "Hidden/Universal Render Pipeline/FinalPost", "Hidden/Universal Render Pipeline/LutBuilderLdr", "Hidden/Universal Render Pipeline/LutBuilderHdr", "Hidden/Universal Render Pipeline/StopNaN", "Hidden/Universal Render Pipeline/FXAA", "Hidden/Universal Render Pipeline/SubpixelMorphologicalAntialiasing", "Hidden/Universal Render Pipeline/CoreBlit", "Hidden/Universal Render Pipeline/CopyDepth", "Hidden/Universal Render Pipeline/CameraMotionVectors", "Hidden/Universal Render Pipeline/ScreenSpaceShadows", "Hidden/Universal Render Pipeline/Sampling", "Hidden/Universal Render Pipeline/Scaling Setup", "Hidden/Universal Render Pipeline/Edge Adaptive Spatial Upsampling", "Hidden/Universal Render Pipeline/FallbackError", "Hidden/Universal Render Pipeline/DebugReplacement" })
        { var sh = Shader.Find(n); if (sh != null) wanted.Add(sh); else Debug.Log("MB shader missing " + n); }
        foreach (var guid in AssetDatabase.FindAssets("t:Shader"))
        {
            string p = AssetDatabase.GUIDToAssetPath(guid);
            if (p.ToLower().Contains("gltf")) { var sh = AssetDatabase.LoadAssetAtPath<Shader>(p); if (sh != null) wanted.Add(sh); }
        }
        MakeBaseMat("BaseLit", "Universal Render Pipeline/Lit", null);
        MakeBaseMat("BaseLitNormal", "Universal Render Pipeline/Lit", "_NORMALMAP");
        MakeBaseMat("BaseLitEmis", "Universal Render Pipeline/Lit", "_EMISSION");
        MakeBaseMat("BaseSky", "Skybox/Panoramic", null);
        MakeBaseMat("BaseParticle", "Universal Render Pipeline/Particles/Unlit", "_SURFACE_TYPE_TRANSPARENT");
        var gs = AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/GraphicsSettings.asset");
        if (gs == null || gs.Length == 0) { Debug.Log("MB cannot open graphics settings"); return; }
        var so = new SerializedObject(gs[0]);
        var arr = so.FindProperty("m_AlwaysIncludedShaders");
        foreach (var sh in wanted)
        {
            bool have = false;
            for (int i = 0; i < arr.arraySize; i++) if (arr.GetArrayElementAtIndex(i).objectReferenceValue == sh) { have = true; break; }
            if (!have) { arr.arraySize++; arr.GetArrayElementAtIndex(arr.arraySize - 1).objectReferenceValue = sh; }
        }
        so.ApplyModifiedPropertiesWithoutUndo();
        AssetDatabase.SaveAssets();
        Debug.Log("MB pinned shaders " + wanted.Count);
    }

    static void MakeBaseMat(string name, string shader, string keyword)
    {
        var sh = Shader.Find(shader); if (sh == null) { Debug.Log("MB base mat shader missing " + shader); return; }
        string path = "Assets/Resources/MB/" + name + ".mat";
        var m = AssetDatabase.LoadAssetAtPath<Material>(path);
        if (m == null) { m = new Material(sh); AssetDatabase.CreateAsset(m, path); }
        m.shader = sh;
        if (keyword != null) m.EnableKeyword(keyword);
        if (keyword == "_NORMALMAP") m.SetFloat("_BumpScale", 1f);
        if (keyword == "_EMISSION") { m.SetColor("_EmissionColor", Color.white); }
        if (keyword == "_SURFACE_TYPE_TRANSPARENT") { m.SetFloat("_Surface", 1f); m.renderQueue = 3000; }
        EditorUtility.SetDirty(m);
    }

    [MenuItem("MB/Build Web")]
    public static void Build()
    {
        string scene = "Assets/Scenes/SampleScene.unity";
        PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Disabled; // host serves its own compression
        PlayerSettings.WebGL.decompressionFallback = false;
        PlayerSettings.WebGL.dataCaching = true;
        PlayerSettings.WebGL.template = "APPLICATION:Minimal";
        PlayerSettings.SetManagedStrippingLevel(UnityEditor.Build.NamedBuildTarget.WebGL, ManagedStrippingLevel.Low);
        KeepShaders();
        var opts = new BuildPlayerOptions { scenes = new[] { scene }, locationPathName = "WebBuild", target = BuildTarget.WebGL, options = BuildOptions.None };
        BuildReport r = BuildPipeline.BuildPlayer(opts);
        Debug.Log("MB webbuild " + r.summary.result + " size " + r.summary.totalSize);
    }
}
#endif

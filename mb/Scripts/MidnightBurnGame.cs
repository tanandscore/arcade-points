using System.Collections.Generic;
using System.Runtime.InteropServices;
using UnityEngine;
using UnityEngine.InputSystem;

// Midnight Burn (Unity) - first playable slice.
// A wet night city built from the site's own real building and lamp models, with a real car you drive.
public class MidnightBurnGame : MonoBehaviour
{
#if UNITY_WEBGL && !UNITY_EDITOR
    [DllImport("__Internal")] static extern void MBExit();
#else
    static void MBExit() { Debug.Log("MB exit requested"); }
#endif

    const float BLOCK = 110f, ROAD = 18f, PLOT = BLOCK - ROAD;
    const int GRID = 9; // blocks per side

    class CarDef { public string res; public string name; public float wheelbase, topSpeed, power, lengthHint; }
    static readonly CarDef[] CARS = {
        new CarDef { res = "gtr",  name = "Longtail GTR", wheelbase = 2.78f, topSpeed = 84f, power = 10.5f },
        new CarDef { res = "m4",   name = "Coupe M4",     wheelbase = 2.85f, topSpeed = 80f, power = 9.6f },
        new CarDef { res = "gt3r", name = "Rear-Engine GT3", wheelbase = 2.46f, topSpeed = 82f, power = 10.0f },
    };
    int carIndex;

    // ---- world ----
    Transform world; readonly List<Chunk> chunks = new List<Chunk>();
    class Chunk { public GameObject go; public Vector3 c; }
    System.Random rng = new System.Random(77);
    Material roadMat, plotMat, bldMat, propMat, markMat, poolMat;
    GameObject cityLib, propLib;
    readonly List<Transform> bldTemplates = new List<Transform>(); readonly List<Vector3> bldSize = new List<Vector3>();
    readonly List<Transform> lampTemplates = new List<Transform>(); readonly List<float> lampH = new List<float>();

    // ---- car ----
    Transform car, model, body; Rigidbody rb; Light headL, headR; Light[] tail = new Light[2];
    Transform[] steerN = new Transform[2]; Transform[] spinN = new Transform[4]; Vector3[] spinAxis = new Vector3[4]; Quaternion[] steerRest = new Quaternion[2]; Quaternion[] spinRest = new Quaternion[4];
    float wheelR = 0.34f; float wheelAngle; float steerAngle; float rpm = 900f; int gear = 1;
    float thr, brk, steerIn, nitro = 1f; bool hand, boosting; float vF, vL; float roll, pitch; float lastVF;
    float skid;

    // ---- camera ----
    Camera cam; int camMode; Vector3 camPos; float camYaw; float shake;

    // ---- ui ----
    bool paused; float fps = 60f; GUIStyle big, mid, small;
    AudioSource engineSrc; float synthPhase, synthPhase2, synthNoise; volatile float aRpm = 900f, aThr; volatile bool aOn;
    uint nseed = 12345u; int sr = 48000; float lp1, lp2;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void Boot() { new GameObject("MidnightBurnGame").AddComponent<MidnightBurnGame>(); }

    static Material BaseMat(string res, string shaderName)
    {
        var m = Resources.Load<Material>("MB/" + res);
        if (m != null) return m;
        var sh = Shader.Find(shaderName); Debug.Log("MB base material " + res + " missing, using shader find " + (sh != null));
        return sh != null ? new Material(sh) : null;
    }

    void Start()
    {
        foreach (var v in FindObjectsByType<UnityEngine.Rendering.Volume>(FindObjectsSortMode.None)) v.enabled = false;
        foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.None)) l.enabled = false;
        QualitySettings.shadows = ShadowQuality.Disable;
        Application.targetFrameRate = 120;
        world = new GameObject("World").transform;
        BuildLook();
        BuildMaterials();
        LoadLibraries();
        BuildGround();
        BuildCity();
        SpawnCar(0);
        BuildCamera();
        BuildPost();
        BuildEngineSound();
        BakeReflections();
        Debug.Log("MB diag road=" + (roadMat != null && roadMat.shader != null ? roadMat.shader.name + " sup=" + roadMat.shader.isSupported : "null") + " bld=" + (bldMat != null && bldMat.shader != null ? bldMat.shader.name + " sup=" + bldMat.shader.isSupported : "null") + " rp=" + (UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline != null ? UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline.name : "none") + " cube=" + SystemInfo.supportsRenderToCubemap);
        Debug.Log("MB ready chunks=" + chunks.Count + " bld=" + bldTemplates.Count + " lamps=" + lampTemplates.Count);
    }

    // ------------------------------------------------------------------ look
    void BuildLook()
    {
        RenderSettings.fog = true; RenderSettings.fogMode = FogMode.ExponentialSquared; RenderSettings.fogDensity = 0.0042f; RenderSettings.fogColor = new Color(0.030f, 0.040f, 0.075f);
        RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat; RenderSettings.ambientLight = new Color(0.10f, 0.12f, 0.20f);
        var sun = new GameObject("Moon").AddComponent<Light>(); sun.type = LightType.Directional; sun.color = new Color(0.55f, 0.65f, 1f); sun.intensity = 0.55f; sun.shadows = LightShadows.None;
        sun.transform.rotation = Quaternion.Euler(48, -35, 0);
        var skyMat = BaseMat("BaseSky", "Skybox/Panoramic");
        if (skyMat != null)
        {
            var sm = new Material(skyMat); var t = Resources.Load<Texture2D>("MB/night_sky");
            if (t != null) { sm.SetTexture("_MainTex", t); sm.SetFloat("_Exposure", 0.9f); RenderSettings.skybox = sm; }
        }
    }

    void BuildMaterials()
    {
        var asph = Resources.Load<Texture2D>("MB/asphalt"); var conc = Resources.Load<Texture2D>("MB/concrete");
        roadMat = new Material(BaseMat("BaseLit", "Universal Render Pipeline/Lit"));
        roadMat.SetTexture("_BaseMap", asph); roadMat.SetTextureScale("_BaseMap", new Vector2(GRID * BLOCK / 7f, GRID * BLOCK / 7f)); roadMat.SetColor("_BaseColor", new Color(0.55f, 0.56f, 0.6f)); roadMat.SetFloat("_Smoothness", 0.88f); roadMat.SetFloat("_Metallic", 0.0f);
        plotMat = new Material(BaseMat("BaseLit", "Universal Render Pipeline/Lit"));
        plotMat.SetTexture("_BaseMap", conc); plotMat.SetTextureScale("_BaseMap", new Vector2(10, 10)); plotMat.SetColor("_BaseColor", new Color(0.5f, 0.5f, 0.55f)); plotMat.SetFloat("_Smoothness", 0.35f);
        markMat = new Material(BaseMat("BaseLit", "Universal Render Pipeline/Lit")); markMat.SetColor("_BaseColor", new Color(0.85f, 0.85f, 0.8f)); markMat.SetFloat("_Smoothness", 0.7f);
        bldMat = new Material(BaseMat("BaseLitEmis", "Universal Render Pipeline/Lit"));
        bldMat.SetTexture("_BaseMap", Resources.Load<Texture2D>("MB/city_atlas")); bldMat.SetColor("_BaseColor", new Color(0.8f, 0.82f, 0.9f)); bldMat.SetFloat("_Smoothness", 0.45f); bldMat.SetFloat("_Cull", 0);
        bldMat.EnableKeyword("_EMISSION"); bldMat.SetTexture("_EmissionMap", Resources.Load<Texture2D>("MB/city_win")); bldMat.SetColor("_EmissionColor", new Color(0.5f, 0.38f, 0.25f));
        propMat = new Material(BaseMat("BaseLitEmis", "Universal Render Pipeline/Lit"));
        propMat.SetTexture("_BaseMap", Resources.Load<Texture2D>("MB/props_atlas")); propMat.SetColor("_BaseColor", Color.white); propMat.SetFloat("_Smoothness", 0.4f); propMat.SetFloat("_Cull", 0);
        propMat.EnableKeyword("_EMISSION"); propMat.SetTexture("_EmissionMap", Resources.Load<Texture2D>("MB/props_win")); propMat.SetColor("_EmissionColor", new Color(4f, 3.2f, 2f));
        var pm = BaseMat("BaseParticle", "Universal Render Pipeline/Particles/Unlit");
        poolMat = pm != null ? new Material(pm) : null;
        if (poolMat != null)
        {
            poolMat.SetTexture("_BaseMap", SoftTex()); poolMat.SetColor("_BaseColor", new Color(1f, 0.78f, 0.45f, 0.34f));
            poolMat.SetFloat("_Surface", 1f); poolMat.SetFloat("_Blend", 0f); poolMat.SetFloat("_SrcBlend", 5f); poolMat.SetFloat("_DstBlend", 10f); poolMat.SetFloat("_ZWrite", 0f); poolMat.EnableKeyword("_SURFACE_TYPE_TRANSPARENT"); poolMat.renderQueue = 3000; poolMat.SetOverrideTag("RenderType", "Transparent");
        }
    }

    Texture2D SoftTex()
    {
        int T = 64; var tex = new Texture2D(T, T, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp }; var px = new Color32[T * T];
        for (int y = 0; y < T; y++) for (int x = 0; x < T; x++) { float d = Mathf.Sqrt((x - T / 2f) * (x - T / 2f) + (y - T / 2f) * (y - T / 2f)) / (T / 2f); float a = Mathf.Clamp01(1f - d); a = a * a * (3 - 2 * a); px[y * T + x] = new Color32(255, 255, 255, (byte)(a * 255)); }
        tex.SetPixels32(px); tex.Apply(); return tex;
    }

    // ------------------------------------------------------------------ models
    static bool WorldBounds(GameObject go, out Bounds bb)
    {
        bb = new Bounds(go.transform.position, Vector3.zero); bool any = false;
        foreach (var mf in go.GetComponentsInChildren<MeshFilter>(true))
        {
            var m = mf.sharedMesh; if (m == null) continue; m.RecalculateBounds(); var lb = m.bounds;
            for (int i = 0; i < 8; i++) { var c = lb.center + Vector3.Scale(lb.extents, new Vector3((i & 1) == 0 ? -1 : 1, (i & 2) == 0 ? -1 : 1, (i & 4) == 0 ? -1 : 1)); var w = mf.transform.TransformPoint(c); if (!any) { bb = new Bounds(w, Vector3.zero); any = true; } else bb.Encapsulate(w); }
        }
        foreach (var sm in go.GetComponentsInChildren<SkinnedMeshRenderer>(true))
        {
            var m = sm.sharedMesh; if (m == null) continue; m.RecalculateBounds(); var lb = m.bounds;
            for (int i = 0; i < 8; i++) { var c = lb.center + Vector3.Scale(lb.extents, new Vector3((i & 1) == 0 ? -1 : 1, (i & 2) == 0 ? -1 : 1, (i & 4) == 0 ? -1 : 1)); var w = sm.transform.TransformPoint(c); if (!any) { bb = new Bounds(w, Vector3.zero); any = true; } else bb.Encapsulate(w); }
        }
        return any;
    }

    // Take the children of a library model (one per building / lamp), scale each to its real height and keep as hidden templates.
    void LoadLibraries()
    {
        var cp = Resources.Load<GameObject>("MB/city_md");
        if (cp != null)
        {
            cityLib = Instantiate(cp); cityLib.name = "CityLib"; cityLib.SetActive(true);
            var targets = new Dictionary<string, float> {
                {"new_york_city_2",57.59f},{"new_york_city_3",58.22f},{"new_york_city_6",61.54f},{"new_york_city_5",72.46f},{"new_york_city_8",112.1f},{"new_york_city_9",93.66f},
                {"city__1__1",20.11f},{"city__1__2",20.11f},{"building_0",33.02f},{"cyberpunk_city_0",59.27f},{"cyberpunk_city_1",50.91f},{"cyberpunk_city_4",98.31f},
                {"cyberpunk_city_5",79.85f},{"cyberpunk_city_6",104.99f},{"cyberpunk_city_7",93.25f},{"cyberpunk_city_8",80.08f},{"cyberpunk_city_9",95.72f},{"city_for_my_game_0",58.89f} };
            var kids = new List<Transform>(); CollectNamed(cityLib.transform, targets.Keys, kids);
            foreach (var k in kids)
            {
                var g = k.gameObject; if (!WorldBounds(g, out var b) || b.size.y < 0.0001f) continue;
                float f = targets[k.name] / b.size.y; k.localScale *= f; k.SetParent(null, true); WorldBounds(g, out b);
                bldTemplates.Add(k); bldSize.Add(b.size);
                foreach (var r in g.GetComponentsInChildren<Renderer>(true)) { var ms = new Material[r.sharedMaterials.Length]; for (int i = 0; i < ms.Length; i++) ms[i] = bldMat; r.sharedMaterials = ms; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false; }
                g.SetActive(false);
            }
            Destroy(cityLib);
        }
        var pp = Resources.Load<GameObject>("MB/props_md");
        if (pp != null)
        {
            propLib = Instantiate(pp); var kids = new List<Transform>(); var names = new List<string> { "lamp_0", "lamp_1", "lamp_2", "lamp_3", "lamp_4", "lamp_5" };
            CollectNamed(propLib.transform, names, kids);
            foreach (var k in kids)
            {
                var g = k.gameObject; if (!WorldBounds(g, out var b) || b.size.y < 0.0001f) continue;
                float f = 8f / b.size.y; k.localScale *= f; k.SetParent(null, true); WorldBounds(g, out b);
                lampTemplates.Add(k); lampH.Add(b.size.y);
                foreach (var r in g.GetComponentsInChildren<Renderer>(true)) { var ms = new Material[r.sharedMaterials.Length]; for (int i = 0; i < ms.Length; i++) ms[i] = propMat; r.sharedMaterials = ms; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; }
                g.SetActive(false);
            }
            Destroy(propLib);
        }
    }

    static void CollectNamed(Transform root, IEnumerable<string> names, List<Transform> outList)
    {
        var set = new HashSet<string>(names);
        foreach (var t in root.GetComponentsInChildren<Transform>(true)) if (set.Contains(t.name) && t != root) { bool inside = false; for (var p = t.parent; p != null && p != root; p = p.parent) if (set.Contains(p.name)) inside = true; if (!inside) outList.Add(t); }
    }

    // ------------------------------------------------------------------ ground & city
    void BuildGround()
    {
        var g = GameObject.CreatePrimitive(PrimitiveType.Plane); g.name = "Roads"; g.transform.SetParent(world);
        float size = GRID * BLOCK + 400f; g.transform.localScale = new Vector3(size / 10f, 1, size / 10f); g.transform.position = Vector3.zero;
        g.GetComponent<MeshRenderer>().sharedMaterial = roadMat; roadMat.SetTextureScale("_BaseMap", new Vector2(size / 7f, size / 7f));
        g.GetComponent<MeshRenderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
    }

    void BuildCity()
    {
        float half = GRID * BLOCK / 2f;
        // lane markings: one combined mesh
        var verts = new List<Vector3>(); var tris = new List<int>();
        for (int i = 0; i <= GRID; i++)
        {
            float c = -half + i * BLOCK;
            for (float t = -half; t < half; t += 9f)
            {
                if (Mathf.Repeat(t + half, BLOCK) > BLOCK - ROAD - 2f || Mathf.Repeat(t + half, BLOCK) < 2f) { } // skip near intersections handled below
                float tm = Mathf.Repeat(t + half, BLOCK); if (tm > BLOCK - ROAD * 0.5f - 4f || tm < ROAD * 0.5f + 2f) continue;
                Quad(verts, tris, new Vector3(c, 0.03f, t), new Vector3(c, 0.03f, t + 4.5f), 0.18f);
                Quad(verts, tris, new Vector3(t, 0.03f, c), new Vector3(t + 4.5f, 0.03f, c), 0.18f);
            }
        }
        var mm = new Mesh { indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 }; mm.SetVertices(verts); mm.SetTriangles(tris, 0); mm.RecalculateNormals();
        var mk = new GameObject("Markings"); mk.transform.SetParent(world); mk.AddComponent<MeshFilter>().sharedMesh = mm; mk.AddComponent<MeshRenderer>().sharedMaterial = markMat;

        // blocks
        for (int bx = 0; bx < GRID; bx++) for (int bz = 0; bz < GRID; bz++)
        {
            var cen = new Vector3(-half + (bx + 0.5f) * BLOCK, 0, -half + (bz + 0.5f) * BLOCK);
            var go = new GameObject("Block"); go.transform.SetParent(world); go.transform.position = cen;
            var ch = new Chunk { go = go, c = cen }; chunks.Add(ch);
            // plot slab (sidewalk)
            var slab = GameObject.CreatePrimitive(PrimitiveType.Cube); slab.transform.SetParent(go.transform); slab.transform.localScale = new Vector3(PLOT, 0.3f, PLOT); slab.transform.localPosition = new Vector3(0, 0.15f, 0);
            slab.GetComponent<MeshRenderer>().sharedMaterial = plotMat; slab.GetComponent<MeshRenderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            // buildings in 2x2 cells
            float cell = PLOT / 2f; int center = (Mathf.Abs(bx - GRID / 2) + Mathf.Abs(bz - GRID / 2));
            for (int ix = 0; ix < 2; ix++) for (int iz = 0; iz < 2; iz++)
            {
                if (bldTemplates.Count == 0) break;
                var cp = cen + new Vector3((ix - 0.5f) * cell, 0, (iz - 0.5f) * cell);
                int pick = -1;
                for (int tries = 0; tries < 12; tries++)
                {
                    int k = rng.Next(bldTemplates.Count); float need = Mathf.Max(bldSize[k].x, bldSize[k].z);
                    if (need * 0.7f <= cell - 6f) { pick = k; break; }
                }
                if (pick < 0) pick = 0;
                var inst = Instantiate(bldTemplates[pick].gameObject, go.transform); inst.SetActive(true);
                float fit = Mathf.Min(1f, (cell - 5f) / Mathf.Max(bldSize[pick].x, bldSize[pick].z));
                // keep proportions, only scale down to fit the plot
                inst.transform.localScale *= fit;
                inst.transform.rotation = Quaternion.Euler(0, 90 * rng.Next(4), 0) * inst.transform.rotation;
                if (WorldBounds(inst, out var bb))
                {
                    inst.transform.position += new Vector3(cp.x - bb.center.x, 0.3f - bb.min.y, cp.z - bb.center.z);
                    WorldBounds(inst, out bb);
                    var col = new GameObject("Col"); col.transform.SetParent(go.transform); col.transform.position = bb.center; col.transform.rotation = Quaternion.identity;
                    var bc = col.AddComponent<BoxCollider>(); bc.size = bb.size * 0.96f;
                }
            }
            // street lamps along block edges
            if (lampTemplates.Count > 0)
            {
                var pv = new List<Vector3>(); var pt = new List<int>();
                for (int side = 0; side < 4; side++) for (int n = 0; n < 2; n++)
                {
                    float along = (n - 0.5f) * (PLOT * 0.55f); float edge = PLOT / 2f - 1.2f;
                    Vector3 pos = side == 0 ? new Vector3(along, 0.3f, edge) : side == 1 ? new Vector3(along, 0.3f, -edge) : side == 2 ? new Vector3(edge, 0.3f, along) : new Vector3(-edge, 0.3f, along);
                    var lamp = Instantiate(lampTemplates[rng.Next(lampTemplates.Count)].gameObject, go.transform); lamp.SetActive(true);
                    float yaw = side == 0 ? 180 : side == 1 ? 0 : side == 2 ? 90 : 270; lamp.transform.rotation = Quaternion.Euler(0, yaw, 0) * lamp.transform.rotation;
                    if (WorldBounds(lamp, out var lb)) lamp.transform.position += cen + pos - new Vector3(lb.center.x, lb.min.y, lb.center.z) + new Vector3(0, 0, 0);
                    // light pool on the road beside the lamp
                    Vector3 toRoad = side == 0 ? Vector3.forward : side == 1 ? Vector3.back : side == 2 ? Vector3.right : Vector3.left;
                    Vector3 pc = cen + pos + toRoad * 5.5f; pc.y = 0.05f; Quad2(pv, pt, pc, 12f);
                }
                if (poolMat != null)
                {
                    var pm = new Mesh { indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 }; pm.SetVertices(pv); pm.SetTriangles(pt, 0);
                    var uvs = new Vector2[pv.Count]; for (int i = 0; i < uvs.Length; i += 4) { uvs[i] = new Vector2(0, 0); uvs[i + 1] = new Vector2(1, 0); uvs[i + 2] = new Vector2(1, 1); uvs[i + 3] = new Vector2(0, 1); }
                    pm.uv = uvs; pm.RecalculateNormals();
                    var po = new GameObject("Pools"); po.transform.SetParent(go.transform, true); po.AddComponent<MeshFilter>().sharedMesh = pm; var mr = po.AddComponent<MeshRenderer>(); mr.sharedMaterial = poolMat; mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                }
            }
        }
    }

    static void Quad(List<Vector3> v, List<int> t, Vector3 a, Vector3 b, float w)
    {
        Vector3 d = (b - a).normalized; Vector3 s = Vector3.Cross(Vector3.up, d) * w * 0.5f; int i = v.Count;
        v.Add(a - s); v.Add(a + s); v.Add(b + s); v.Add(b - s); t.Add(i); t.Add(i + 2); t.Add(i + 1); t.Add(i); t.Add(i + 3); t.Add(i + 2);
    }
    static void Quad2(List<Vector3> v, List<int> t, Vector3 c, float r)
    {
        int i = v.Count; v.Add(c + new Vector3(-r, 0, -r)); v.Add(c + new Vector3(r, 0, -r)); v.Add(c + new Vector3(r, 0, r)); v.Add(c + new Vector3(-r, 0, r));
        t.Add(i); t.Add(i + 2); t.Add(i + 1); t.Add(i); t.Add(i + 3); t.Add(i + 2);
    }

    float chunkT;
    void UpdateChunks()
    {
        Vector3 p = car.position; float r = 330f;
        foreach (var c in chunks) { bool on = (c.c - p).sqrMagnitude < r * r; if (c.go.activeSelf != on) c.go.SetActive(on); }
    }

    // ------------------------------------------------------------------ car
    void SpawnCar(int idx)
    {
        carIndex = idx; var def = CARS[idx];
        Vector3 pos = new Vector3(0, 0.1f, -GRID * BLOCK / 2f + BLOCK * 0.5f); Quaternion rot = Quaternion.identity;
        if (car != null) { pos = car.position; rot = car.rotation; Destroy(car.gameObject); }
        var root = new GameObject("Car"); root.transform.position = pos; root.transform.rotation = rot; car = root.transform;
        rb = root.AddComponent<Rigidbody>(); rb.mass = 1500f; rb.linearDamping = 0f; rb.angularDamping = 0f; rb.interpolation = RigidbodyInterpolation.Interpolate; rb.constraints = RigidbodyConstraints.FreezePositionY | RigidbodyConstraints.FreezeRotationX | RigidbodyConstraints.FreezeRotationZ;
        rb.collisionDetectionMode = CollisionDetectionMode.Continuous;
        var bc = root.AddComponent<BoxCollider>(); bc.size = new Vector3(1.9f, 1.2f, 4.5f); bc.center = new Vector3(0, 0.7f, 0);
        bc.material = new PhysicsMaterial { dynamicFriction = 0f, staticFriction = 0f, frictionCombine = PhysicsMaterialCombine.Minimum, bounciness = 0.05f, bounceCombine = PhysicsMaterialCombine.Minimum };
        var prefab = Resources.Load<GameObject>("MB/" + def.res);
        if (prefab == null) { Debug.Log("MB missing car " + def.res); return; }
        var m = Instantiate(prefab, root.transform); m.transform.localPosition = Vector3.zero; model = m.transform; body = Find(m.transform, "body");
        steerN[0] = Find(m.transform, "steer_FL"); steerN[1] = Find(m.transform, "steer_FR");
        spinN[0] = Find(m.transform, "spin_FL"); spinN[1] = Find(m.transform, "spin_FR"); spinN[2] = Find(m.transform, "spin_RL"); spinN[3] = Find(m.transform, "spin_RR");
        // forward direction from wheel positions
        Vector3 front = (spinN[0].position + spinN[1].position) * 0.5f, rear = (spinN[2].position + spinN[3].position) * 0.5f; Vector3 fwd = front - rear; fwd.y = 0;
        float wb = fwd.magnitude; fwd = wb > 0.0001f ? fwd / wb : Vector3.forward;
        model.rotation = Quaternion.FromToRotation(fwd, root.transform.forward) * model.rotation;
        // scale by wheelbase
        front = (spinN[0].position + spinN[1].position) * 0.5f; rear = (spinN[2].position + spinN[3].position) * 0.5f; wb = Vector3.Distance(front, rear);
        float f = def.wheelbase / Mathf.Max(wb, 0.0001f); model.localScale *= f;
        // wheel radius and lift so the tyres touch the road
        Bounds wbnds; wheelR = 0.34f;
        if (WorldBounds(spinN[0].gameObject, out wbnds)) wheelR = wbnds.size.y * 0.5f;
        WorldBounds(m, out var all);
        model.position += new Vector3(root.transform.position.x - all.center.x, 0, root.transform.position.z - all.center.z) + Vector3.up * (root.transform.position.y - all.min.y + 0.0f);
        // wheel spin axes (thinnest direction of the wheel mesh, in the node's own space)
        for (int i = 0; i < 4; i++)
        {
            spinRest[i] = spinN[i].localRotation; spinAxis[i] = Vector3.right;
            Vector3 ext = Vector3.zero; bool any = false; Bounds lb = new Bounds();
            foreach (var mf in spinN[i].GetComponentsInChildren<MeshFilter>(true))
            {
                if (mf.sharedMesh == null) continue; mf.sharedMesh.RecalculateBounds(); var mb = mf.sharedMesh.bounds;
                for (int c = 0; c < 8; c++) { var cc = mb.center + Vector3.Scale(mb.extents, new Vector3((c & 1) == 0 ? -1 : 1, (c & 2) == 0 ? -1 : 1, (c & 4) == 0 ? -1 : 1)); var w = spinN[i].InverseTransformPoint(mf.transform.TransformPoint(cc)); if (!any) { lb = new Bounds(w, Vector3.zero); any = true; } else lb.Encapsulate(w); }
            }
            if (any) { ext = lb.size; spinAxis[i] = ext.x <= ext.y && ext.x <= ext.z ? Vector3.right : (ext.y <= ext.z ? Vector3.up : Vector3.forward); }
        }
        for (int i = 0; i < 2; i++) steerRest[i] = steerN[i].localRotation;
        // lights
        headL = MakeSpot(root.transform, new Vector3(-0.7f, 0.75f, 2.2f)); headR = MakeSpot(root.transform, new Vector3(0.7f, 0.75f, 2.2f));
        for (int i = 0; i < 2; i++) { var g = new GameObject("Tail"); g.transform.SetParent(root.transform); g.transform.localPosition = new Vector3(i == 0 ? -0.7f : 0.7f, 0.85f, -2.3f); var l = g.AddComponent<Light>(); l.type = LightType.Point; l.color = new Color(1, 0.1f, 0.05f); l.range = 6f; l.intensity = 0.8f; l.shadows = LightShadows.None; tail[i] = l; }
        foreach (var r in m.GetComponentsInChildren<Renderer>(true)) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        modelBase = model.localRotation; modelBaseSet = true;
        vF = vL = 0; Debug.Log("MB car " + def.name + " wheelbase=" + wb + " scale=" + f + " wheelR=" + wheelR + " axis0=" + spinAxis[0]);
    }

    Light MakeSpot(Transform parent, Vector3 lp)
    {
        var g = new GameObject("Head"); g.transform.SetParent(parent); g.transform.localPosition = lp; g.transform.localRotation = Quaternion.Euler(6, 0, 0);
        var l = g.AddComponent<Light>(); l.type = LightType.Spot; l.spotAngle = 62f; l.innerSpotAngle = 25f; l.range = 70f; l.intensity = 70f; l.color = new Color(1f, 0.95f, 0.85f); l.shadows = LightShadows.None; return l;
    }

    static Transform Find(Transform root, string name) { foreach (var t in root.GetComponentsInChildren<Transform>(true)) if (t.name == name) return t; return root; }

    // ------------------------------------------------------------------ camera, post, sound
    void BuildCamera()
    {
        cam = Camera.main; if (cam == null) { var g = new GameObject("Cam"); cam = g.AddComponent<Camera>(); g.tag = "MainCamera"; }
        cam.clearFlags = CameraClearFlags.Skybox; cam.nearClipPlane = 0.2f; cam.farClipPlane = 900f; cam.fieldOfView = 62f; camYaw = car.eulerAngles.y;
        camPos = car.position - car.forward * 6f + Vector3.up * 2.2f; cam.transform.position = camPos;
    }

    void BuildPost()
    {
        var vg = new GameObject("Look"); var vol = vg.AddComponent<UnityEngine.Rendering.Volume>(); vol.isGlobal = true; vol.priority = 10;
        var prof = ScriptableObject.CreateInstance<UnityEngine.Rendering.VolumeProfile>(); vol.profile = prof;
        var bl = prof.Add<UnityEngine.Rendering.Universal.Bloom>(true); bl.threshold.Override(1.2f); bl.intensity.Override(0.7f); bl.scatter.Override(0.75f);
        var tm = prof.Add<UnityEngine.Rendering.Universal.Tonemapping>(true); tm.mode.Override(UnityEngine.Rendering.Universal.TonemappingMode.ACES);
        var vi = prof.Add<UnityEngine.Rendering.Universal.Vignette>(true); vi.intensity.Override(0.34f); vi.smoothness.Override(0.55f);
        var ca = prof.Add<UnityEngine.Rendering.Universal.ColorAdjustments>(true); ca.postExposure.Override(0.55f); ca.contrast.Override(18f); ca.saturation.Override(10f);
        var wb = prof.Add<UnityEngine.Rendering.Universal.WhiteBalance>(true); wb.temperature.Override(-8f);
        var cab = prof.Add<UnityEngine.Rendering.Universal.ChromaticAberration>(true); cab.intensity.Override(0.12f);
        var ad = cam.GetComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>(); if (ad == null) ad = cam.gameObject.AddComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>();
        ad.renderPostProcessing = true; ad.antialiasing = UnityEngine.Rendering.Universal.AntialiasingMode.FastApproximateAntialiasing;
    }

    void BakeReflections()
    {
        foreach (var c in chunks) c.go.SetActive(true);
        var rt = new RenderTexture(128, 128, 16) { dimension = UnityEngine.Rendering.TextureDimension.Cube, useMipMap = true, autoGenerateMips = true };
        var g = new GameObject("RefCam"); var rc = g.AddComponent<Camera>(); rc.cullingMask = ~0; rc.farClipPlane = 400f; rc.transform.position = new Vector3(0, 14f, -GRID * BLOCK / 2f + BLOCK * 0.5f); rc.enabled = false;
        rc.RenderToCubemap(rt); Destroy(g);
        RenderSettings.defaultReflectionMode = UnityEngine.Rendering.DefaultReflectionMode.Custom; RenderSettings.customReflectionTexture = rt; RenderSettings.reflectionIntensity = 1f;
        UpdateChunks();
    }

    void BuildEngineSound()
    {
        sr = AudioSettings.outputSampleRate;
        engineSrc = gameObject.AddComponent<AudioSource>(); engineSrc.clip = AudioClip.Create("engine", sr, 1, sr, false); var z = new float[sr]; for (int i = 0; i < sr; i++) z[i] = 0.0001f; engineSrc.clip.SetData(z, 0); engineSrc.loop = true; engineSrc.spatialBlend = 0f; engineSrc.volume = 0.7f; engineSrc.Play(); aOn = true;
    }

    void OnAudioFilterRead(float[] data, int channels)
    {
        if (!aOn) return; float rpmL = aRpm, th = aThr; float f0 = rpmL / 60f * 4f; // 4 firing events per revolution (V8)
        for (int i = 0; i < data.Length; i += channels)
        {
            synthPhase += f0 / sr; if (synthPhase > 1f) synthPhase -= 1f; synthPhase2 += f0 * 0.5f / sr; if (synthPhase2 > 1f) synthPhase2 -= 1f;
            float s = Mathf.Sin(synthPhase * 6.2832f) * 0.5f + Mathf.Sin(synthPhase * 12.566f) * 0.32f + Mathf.Sin(synthPhase * 18.85f) * 0.2f + Mathf.Sin(synthPhase2 * 6.2832f) * 0.35f;
            s += (synthPhase < 0.18f ? 0.35f : -0.08f) * (0.4f + th);
            nseed = nseed * 1664525u + 1013904223u; synthNoise = synthNoise * 0.9f + (((nseed >> 8) & 0xFFFF) / 65535f - 0.5f) * 0.1f; s += synthNoise * (0.25f + th * 0.5f);
            float cut = 0.04f + th * 0.12f + (rpmL / 8000f) * 0.12f; lp1 += (s - lp1) * cut; lp2 += (lp1 - lp2) * cut;
            float o = lp2 * (0.55f + th * 0.6f); o = (float)System.Math.Tanh(o * 1.8f) * 0.7f;
            for (int c = 0; c < channels; c++) data[i + c] += o;
        }
    }

    // ------------------------------------------------------------------ update
    void Update()
    {
        fps = Mathf.Lerp(fps, 1f / Mathf.Max(Time.unscaledDeltaTime, 0.0001f), 0.05f);
        var kb = Keyboard.current; if (kb == null) return;
        if (kb.escapeKey.wasPressedThisFrame) { paused = !paused; Time.timeScale = paused ? 0f : 1f; if (engineSrc) engineSrc.mute = paused; }
        if (paused) return;
        if (kb.cKey.wasPressedThisFrame) camMode = (camMode + 1) % 3;
        if (kb.digit1Key.wasPressedThisFrame) SpawnCar(0); if (kb.digit2Key.wasPressedThisFrame) SpawnCar(1); if (kb.digit3Key.wasPressedThisFrame) SpawnCar(2);
        if (kb.rKey.wasPressedThisFrame) { car.position = new Vector3(0, 0.1f, car.position.z); car.rotation = Quaternion.identity; rb.linearVelocity = Vector3.zero; }
        float t = 0, b = 0, s = 0;
        if (kb.wKey.isPressed || kb.upArrowKey.isPressed) t = 1; if (kb.sKey.isPressed || kb.downArrowKey.isPressed) b = 1;
        if (kb.aKey.isPressed || kb.leftArrowKey.isPressed) s -= 1; if (kb.dKey.isPressed || kb.rightArrowKey.isPressed) s += 1;
        hand = kb.spaceKey.isPressed; boosting = (kb.leftShiftKey.isPressed || kb.rightShiftKey.isPressed) && nitro > 0.02f;
        thr = Mathf.MoveTowards(thr, t, Time.deltaTime * 5f); brk = Mathf.MoveTowards(brk, b, Time.deltaTime * 6f);
        steerIn = Mathf.MoveTowards(steerIn, s, Time.deltaTime * (s == 0 ? 5.5f : 3.2f));
        if (boosting) nitro = Mathf.Max(0, nitro - Time.deltaTime * 0.18f); else nitro = Mathf.Min(1, nitro + Time.deltaTime * 0.05f);
        chunkT -= Time.deltaTime; if (chunkT <= 0) { chunkT = 0.3f; UpdateChunks(); }
        aRpm = rpm; aThr = thr;
        AnimateCar();
    }

    void FixedUpdate()
    {
        if (paused || rb == null) return;
        float dt = Time.fixedDeltaTime; Vector3 v = rb.linearVelocity; v.y = 0; Vector3 fwd = car.forward, right = car.right;
        vF = Vector3.Dot(v, fwd); vL = Vector3.Dot(v, right);
        var def = CARS[carIndex]; float speed = Mathf.Abs(vF);
        // engine pull
        float a = 0f;
        if (thr > 0.01f)
        {
            float tp = Mathf.Clamp01(speed / def.topSpeed); float curve = 1f - Mathf.Pow(tp, 2.3f);
            a = def.power * curve * thr * (boosting ? 1.45f : 1f);
            // traction limit at low speed with wheelspin feel
            a = Mathf.Min(a, 11.5f);
            if (vF < -0.5f) a = def.power * 2f * thr; // braking out of reverse
        }
        float acc = a;
        if (brk > 0.01f) { if (vF > 0.8f) acc -= 30f * brk; else { acc -= 5.5f * brk * (vF > -14f ? 1f : 0f); } }
        float drag = 0.9f + 0.0011f * vF * vF; acc -= Mathf.Sign(vF) * drag * (thr > 0.01f ? 0.5f : 1f);
        if (hand) acc -= Mathf.Sign(vF) * 6f;
        vF += acc * dt;
        // steering
        float maxSteer = Mathf.Lerp(34f, 4.5f, Mathf.Clamp01(speed / 62f)); steerAngle = Mathf.Lerp(steerAngle, steerIn * maxSteer, 1f - Mathf.Exp(-12f * dt));
        float yaw = vF / def.wheelbase * Mathf.Tan(steerAngle * Mathf.Deg2Rad); float maxLat = hand ? 20f : 15f; float yawMax = maxLat / Mathf.Max(speed, 3f); yaw = Mathf.Clamp(yaw, -yawMax, yawMax);
        // grip
        float grip = 9f - 3.2f * thr * Mathf.Clamp01(speed / 45f); if (hand) grip = 1.3f; if (boosting) grip -= 1f;
        vL *= Mathf.Exp(-grip * dt);
        // slip from steering at speed pushes the car sideways a little (understeer / drift feel)
        vL += -yaw * vF * 0.035f * dt * 60f * 0.1f;
        skid = Mathf.Clamp01((Mathf.Abs(vL) - 2.2f) / 5f);
        Vector3 nv = fwd * vF + right * vL; nv.y = 0; rb.linearVelocity = nv; rb.angularVelocity = new Vector3(0, yaw, 0);
        // gearbox and revs
        float[] ratio = { 3.55f, 2.35f, 1.7f, 1.32f, 1.06f, 0.86f }; float kmh = speed * 3.6f; int gnew = 0; float[] up = { 55f, 95f, 135f, 180f, 230f, 999f };
        for (int i = 0; i < 6; i++) { gnew = i; if (kmh < up[i]) break; }
        gear = vF < -0.5f ? 0 : gnew + 1;
        float target = Mathf.Clamp(900f + kmh * ratio[gnew] * 36f * 0.55f, 900f, 7600f); if (thr < 0.05f) target = Mathf.Lerp(target, 1100f, 0.25f);
        rpm = Mathf.Lerp(rpm, target, 1f - Mathf.Exp(-10f * dt));
        // lose speed in a wall hit: physics already changed rb.velocity, nothing else to do
        lastVF = vF;
    }

    void AnimateCar()
    {
        if (car == null || model == null) return;
        float dt = Time.deltaTime; wheelAngle += (vF / Mathf.Max(wheelR, 0.1f)) * Mathf.Rad2Deg * dt;
        for (int i = 0; i < 4; i++) if (spinN[i] != null) spinN[i].localRotation = spinRest[i] * Quaternion.AngleAxis(wheelAngle, spinAxis[i]);
        for (int i = 0; i < 2; i++) if (steerN[i] != null) steerN[i].localRotation = steerRest[i] * Quaternion.AngleAxis(steerAngle, Vector3.up);
        // body roll and pitch
        float acc = (vF - lastVF) / Mathf.Max(Time.fixedDeltaTime, 0.001f); float tr = Mathf.Clamp(-vL * 0.0f + steerAngle * Mathf.Abs(vF) * -0.0018f, -3f, 3f); float tp = Mathf.Clamp(-Mathf.Clamp(acc, -25f, 25f) * 0.06f, -2f, 2f);
        roll = Mathf.Lerp(roll, tr, dt * 6f); pitch = Mathf.Lerp(pitch, tp, dt * 6f);
        if (body != null && body != model) { /* body node tilt: whole model leans a little */ }
        if (tail[0] != null) { float bi = brk > 0.1f ? 3.5f : 0.7f; tail[0].intensity = bi; tail[1].intensity = bi; }
        model.localRotation = Quaternion.Euler(pitch * 0.5f, 0, roll) * baseRot();
    }

    Quaternion modelBase; bool modelBaseSet;
    Quaternion baseRot() { return modelBaseSet ? modelBase : Quaternion.identity; }

    void LateUpdate()
    {
        if (car == null || cam == null) return;
        float dt = Mathf.Min(Time.unscaledDeltaTime, 0.05f); float speed = Mathf.Abs(vF);
        Vector3 vel = rb != null ? rb.linearVelocity : Vector3.zero; vel.y = 0;
        float carYaw = car.eulerAngles.y; float velYaw = vel.magnitude > 6f && vF > 0 ? Mathf.Atan2(vel.x, vel.z) * Mathf.Rad2Deg : carYaw;
        float aim = Mathf.LerpAngle(carYaw, velYaw, 0.35f); camYaw = Mathf.LerpAngle(camYaw, aim, 1f - Mathf.Exp(-4.5f * dt));
        Quaternion q = Quaternion.Euler(0, camYaw, 0);
        float dist = (camMode == 1 ? 9.5f : 6.1f) + speed * 0.018f; float h = camMode == 1 ? 3.2f : 2.1f - Mathf.Clamp01(speed / 80f) * 0.4f;
        Vector3 target;
        if (camMode == 2) { target = car.position + car.forward * 0.4f + Vector3.up * 1.15f; cam.transform.position = target; cam.transform.rotation = Quaternion.Euler(1.5f, carYaw, 0); }
        else
        {
            target = car.position - q * Vector3.forward * dist + Vector3.up * h; camPos = Vector3.Lerp(camPos, target, 1f - Mathf.Exp(-14f * dt)); cam.transform.position = camPos;
            Vector3 look = car.position + Vector3.up * 1.15f + q * Vector3.forward * (2.5f + speed * 0.03f); cam.transform.rotation = Quaternion.LookRotation(look - camPos, Vector3.up);
        }
        shake = Mathf.Lerp(shake, Mathf.Clamp01(speed / 80f) * 0.02f + (boosting ? 0.03f : 0f), dt * 3f);
        cam.transform.position += new Vector3(Mathf.PerlinNoise(Time.time * 14f, 0.1f) - 0.5f, Mathf.PerlinNoise(0.3f, Time.time * 14f) - 0.5f, 0) * shake;
        float fov = 62f + Mathf.Clamp01(speed / 80f) * 16f + (boosting ? 10f : 0f); cam.fieldOfView = Mathf.Lerp(cam.fieldOfView, fov, 1f - Mathf.Exp(-5f * dt));
    }

    // ------------------------------------------------------------------ ui
    void OnGUI()
    {
        if (big == null)
        {
            big = new GUIStyle(GUI.skin.label) { fontSize = 64, fontStyle = FontStyle.Bold, alignment = TextAnchor.LowerRight }; big.normal.textColor = Color.white;
            mid = new GUIStyle(GUI.skin.label) { fontSize = 24, fontStyle = FontStyle.Bold, alignment = TextAnchor.LowerRight }; mid.normal.textColor = new Color(1f, 0.8f, 0.3f);
            small = new GUIStyle(GUI.skin.label) { fontSize = 14 }; small.normal.textColor = new Color(0.9f, 0.9f, 1f, 0.85f);
        }
        float W = Screen.width, H = Screen.height; float kmh = Mathf.Abs(vF) * 3.6f;
        GUI.Label(new Rect(W - 330, H - 150, 300, 80), Mathf.RoundToInt(kmh).ToString(), big); GUI.Label(new Rect(W - 330, H - 82, 300, 30), "km/h   gear " + (gear == 0 ? "R" : gear.ToString()), mid);
        // rev bar
        float rv = Mathf.InverseLerp(900f, 7600f, rpm); GUI.color = new Color(0, 0, 0, 0.5f); GUI.DrawTexture(new Rect(W - 330, H - 46, 300, 10), Texture2D.whiteTexture);
        GUI.color = rv > 0.85f ? new Color(1f, 0.25f, 0.2f) : new Color(1f, 0.8f, 0.3f); GUI.DrawTexture(new Rect(W - 330, H - 46, 300 * rv, 10), Texture2D.whiteTexture);
        GUI.color = new Color(0, 0, 0, 0.5f); GUI.DrawTexture(new Rect(W - 330, H - 30, 300, 6), Texture2D.whiteTexture); GUI.color = new Color(0.3f, 0.7f, 1f); GUI.DrawTexture(new Rect(W - 330, H - 30, 300 * nitro, 6), Texture2D.whiteTexture); GUI.color = Color.white;
        GUI.Label(new Rect(14, 10, 900, 22), "Midnight Burn (Unity) - " + CARS[carIndex].name + "   W/S gas+brake  A/D steer  Space handbrake  Shift nitro  C camera  1 2 3 car  R reset  Esc menu", small);
        GUI.Label(new Rect(14, 30, 300, 22), Mathf.RoundToInt(fps) + " fps", small);
        if (paused)
        {
            GUI.color = new Color(0, 0, 0, 0.6f); GUI.DrawTexture(new Rect(0, 0, W, H), Texture2D.whiteTexture); GUI.color = Color.white;
            float bx = W / 2 - 130, by = H / 2 - 110; var ts = new GUIStyle(GUI.skin.label) { fontSize = 34, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter }; ts.normal.textColor = Color.white;
            GUI.Label(new Rect(bx, by - 60, 260, 50), "PAUSED", ts);
            var bs = new GUIStyle(GUI.skin.button) { fontSize = 22 };
            if (GUI.Button(new Rect(bx, by, 260, 48), "Resume", bs)) { paused = false; Time.timeScale = 1f; if (engineSrc) engineSrc.mute = false; }
            if (GUI.Button(new Rect(bx, by + 60, 260, 48), "Restart car", bs)) { car.position = new Vector3(0, 0.1f, -GRID * BLOCK / 2f + BLOCK * 0.5f); car.rotation = Quaternion.identity; rb.linearVelocity = Vector3.zero; paused = false; Time.timeScale = 1f; if (engineSrc) engineSrc.mute = false; }
            if (GUI.Button(new Rect(bx, by + 120, 260, 48), "Back to Tap & Score", bs)) { Time.timeScale = 1f; MBExit(); }
        }
    }
}

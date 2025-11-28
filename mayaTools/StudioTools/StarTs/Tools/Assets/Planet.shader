Shader "Custom/Planet" {
Properties
    {
        _MainTex ("Surface", 2D) = "black" {}
        _Atmosphere ("Atmosphere", 2D) = "black" {}
        _RimColor ("Rim Light Color", Color) = (1,1,1,1)
        _AtmoClarity ("Atmospheric Clarity", Float) = 2.0
        _ShadowIntensity ("Shadow Intensity", Float) = 0.5
        _ShadowColor ("Shadow Color", Color) = (0,0,0,1)
        //_RotationSurface ("Surface Rotation Speed", Float) = 0.1
        //_RotationCloud ("Cloud Rotation Speed", Float) = 0.1

    }

    SubShader
    {
        Pass
        {
            CGPROGRAM

            #pragma exclude_renderers d3d11 xbox360
            #pragma vertex vert
            #pragma fragment frag

            #include "UnityCG.cginc"

            sampler2D _MainTex;
            sampler2D _Atmosphere;
            half _ShadowIntensity;
            half4 _RimColor;
            half _AtmoClarity;
            half4 _ShadowColor;

            float4 _MainTex_ST;
            float4 _Atmosphere_ST;

            // Must be defined in runtime code: Shader.SetGlobalVector("_Planet_LightDir", someDirectionAsVector3);
            half3 _Planet_LightDir;
            half _ShaderTime;
            //half _RotationSurface;
            //half _RotationCloud;


            struct v2f
            {
                float4 pos: SV_POSITION;
                float2 uv: TEXCOORD0;
                float2 uv2: TEXCOORD1;
                half3 viewDir;
                float3 normal;
                float4 color: COLOR;
            };

            v2f vert(appdata_full v)
            {
                v2f o;
                o.normal = v.normal;
                o.pos = mul(UNITY_MATRIX_MVP, v.vertex);
                o.uv = TRANSFORM_TEX(v.texcoord, _MainTex);
                o.uv2 = TRANSFORM_TEX(v.texcoord, _Atmosphere);
                o.viewDir = normalize(ObjSpaceViewDir(v.vertex));
                //o.uv.x += _ShaderTime * _RotationSurface;
                //o.uv2.x += _ShaderTime * _RotationCloud;

                return o;
            }

            float4 frag(v2f i) : COLOR
            {
                half4 c = tex2D(_MainTex, i.uv);
                half4 d = tex2D(_Atmosphere, i.uv2);
                fixed4 factor = saturate(1 - abs(dot(i.viewDir, i.normal)) * _AtmoClarity);
                factor *= _RimColor;
                fixed4 f = lerp(c, factor, factor.a);
                fixed4 e = lerp(f, d, d.a);
                float3 worldNormal = mul( _Object2World, float4( i.normal, 1.0 ) ).xyz;
                fixed4 shadow = saturate(1 - (dot(normalize(_Planet_LightDir)*50, worldNormal)) * abs(_ShadowIntensity));
                fixed4 g = lerp(e, _ShadowColor * e, shadow);
                return g;
            } 

            ENDCG
        }
    }

    Fallback off
}

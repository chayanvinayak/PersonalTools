Shader "ITK/IgnoreZTexture"
{
    Properties
    {
        _Color("Color", Color) = (1,1,1,1)
        _Albeto("Albeto", 2D) = "white" {}
    }
    SubShader{
        Tags {"Queue" = "Transparent+100" "IgnoreProjector" = "True" "RenderType" = "Transparent"}

        ZTest Always
        ZWrite Off
        Lighting Off
        Fog { Mode Off }

        Blend SrcAlpha OneMinusSrcAlpha

        Pass {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag

            #pragma target 3.0

            #pragma multi_compile_instancing

            #include "UnityCG.cginc"

            struct appdata_t
            {
                float4 vertex : POSITION;
                float4 color : COLOR;
                float2 texcoord : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct v2f
            {
                float4 vertex : SV_POSITION;
                float4 color : COLOR;
                float2 texcoord : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            sampler2D _Albeto;
            float4 _Albeto_ST;
            float4 _Color;

            v2f vert(appdata_t v)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_TRANSFER_INSTANCE_ID(v, o);
                UNITY_INITIALIZE_OUTPUT(v2f, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);

                float4 objPos = v.vertex;
                o.vertex = UnityObjectToClipPos(objPos);
                o.color = v.color * _Color;
                o.texcoord = TRANSFORM_TEX(v.texcoord, _Albeto);
                return o;
            }

            fixed4 frag(v2f i) : SV_Target {
              UNITY_SETUP_INSTANCE_ID(i);
              fixed4 color = i.color * tex2D(_Albeto, i.texcoord);
              return color;
            }
            ENDCG
        }
    }
}

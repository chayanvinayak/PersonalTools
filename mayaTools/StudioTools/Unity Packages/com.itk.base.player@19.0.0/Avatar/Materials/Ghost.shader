Shader "ITK/Ghost"
{
    Properties
    {
        _Color("Color", Color) = (1,1,1,1)
    }
    SubShader{
        Tags {"Queue" = "Transparent+100" "IgnoreProjector" = "True" "RenderType" = "Transparent"}

        ZTest Always
        ZWrite Off
        Lighting Off
        Fog { Mode Off }

        Blend SrcAlpha OneMinusSrcAlpha

        Pass {
            Color[_Color]
        }
    }
}

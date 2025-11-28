//Maya ASCII 2014 scene
//Name: exampleScene.ma
//Last modified: Tue, Oct 21, 2014 05:10:27 PM
//Codeset: 1252
requires maya "2014";
requires -nodeType "mentalrayFramebuffer" -nodeType "mentalrayOutputPass" -nodeType "mentalrayRenderPass"
		 -nodeType "mentalrayUserBuffer" -nodeType "mentalraySubdivApprox" -nodeType "mentalrayCurveApprox"
		 -nodeType "mentalraySurfaceApprox" -nodeType "mentalrayDisplaceApprox" -nodeType "mentalrayOptions"
		 -nodeType "mentalrayGlobals" -nodeType "mentalrayItemsList" -nodeType "mentalrayShader"
		 -nodeType "mentalrayUserData" -nodeType "mentalrayText" -nodeType "mentalrayTessellation"
		 -nodeType "mentalrayPhenomenon" -nodeType "mentalrayLightProfile" -nodeType "mentalrayVertexColors"
		 -nodeType "mentalrayIblShape" -nodeType "mapVizShape" -nodeType "mentalrayCCMeshProxy"
		 -nodeType "cylindricalLightLocator" -nodeType "discLightLocator" -nodeType "rectangularLightLocator"
		 -nodeType "sphericalLightLocator" -nodeType "abcimport" -nodeType "mia_physicalsun"
		 -nodeType "mia_physicalsky" -nodeType "mia_material" -nodeType "mia_material_x" -nodeType "mia_roundcorners"
		 -nodeType "mia_exposure_simple" -nodeType "mia_portal_light" -nodeType "mia_light_surface"
		 -nodeType "mia_exposure_photographic" -nodeType "mia_exposure_photographic_rev" -nodeType "mia_lens_bokeh"
		 -nodeType "mia_envblur" -nodeType "mia_ciesky" -nodeType "mia_photometric_light"
		 -nodeType "mib_texture_vector" -nodeType "mib_texture_remap" -nodeType "mib_texture_rotate"
		 -nodeType "mib_bump_basis" -nodeType "mib_bump_map" -nodeType "mib_passthrough_bump_map"
		 -nodeType "mib_bump_map2" -nodeType "mib_lookup_spherical" -nodeType "mib_lookup_cube1"
		 -nodeType "mib_lookup_cube6" -nodeType "mib_lookup_background" -nodeType "mib_lookup_cylindrical"
		 -nodeType "mib_texture_lookup" -nodeType "mib_texture_lookup2" -nodeType "mib_texture_filter_lookup"
		 -nodeType "mib_texture_checkerboard" -nodeType "mib_texture_polkadot" -nodeType "mib_texture_polkasphere"
		 -nodeType "mib_texture_turbulence" -nodeType "mib_texture_wave" -nodeType "mib_reflect"
		 -nodeType "mib_refract" -nodeType "mib_transparency" -nodeType "mib_continue" -nodeType "mib_opacity"
		 -nodeType "mib_twosided" -nodeType "mib_refraction_index" -nodeType "mib_dielectric"
		 -nodeType "mib_ray_marcher" -nodeType "mib_illum_lambert" -nodeType "mib_illum_phong"
		 -nodeType "mib_illum_ward" -nodeType "mib_illum_ward_deriv" -nodeType "mib_illum_blinn"
		 -nodeType "mib_illum_cooktorr" -nodeType "mib_illum_hair" -nodeType "mib_volume"
		 -nodeType "mib_color_alpha" -nodeType "mib_color_average" -nodeType "mib_color_intensity"
		 -nodeType "mib_color_interpolate" -nodeType "mib_color_mix" -nodeType "mib_color_spread"
		 -nodeType "mib_geo_cube" -nodeType "mib_geo_torus" -nodeType "mib_geo_sphere" -nodeType "mib_geo_cone"
		 -nodeType "mib_geo_cylinder" -nodeType "mib_geo_square" -nodeType "mib_geo_instance"
		 -nodeType "mib_geo_instance_mlist" -nodeType "mib_geo_add_uv_texsurf" -nodeType "mib_photon_basic"
		 -nodeType "mib_light_infinite" -nodeType "mib_light_point" -nodeType "mib_light_spot"
		 -nodeType "mib_light_photometric" -nodeType "mib_cie_d" -nodeType "mib_blackbody"
		 -nodeType "mib_shadow_transparency" -nodeType "mib_lens_stencil" -nodeType "mib_lens_clamp"
		 -nodeType "mib_lightmap_write" -nodeType "mib_lightmap_sample" -nodeType "mib_amb_occlusion"
		 -nodeType "mib_fast_occlusion" -nodeType "mib_map_get_scalar" -nodeType "mib_map_get_integer"
		 -nodeType "mib_map_get_vector" -nodeType "mib_map_get_color" -nodeType "mib_map_get_transform"
		 -nodeType "mib_map_get_scalar_array" -nodeType "mib_map_get_integer_array" -nodeType "mib_fg_occlusion"
		 -nodeType "mib_bent_normal_env" -nodeType "mib_glossy_reflection" -nodeType "mib_glossy_refraction"
		 -nodeType "builtin_bsdf_architectural" -nodeType "builtin_bsdf_architectural_comp"
		 -nodeType "builtin_bsdf_carpaint" -nodeType "builtin_bsdf_ashikhmin" -nodeType "builtin_bsdf_lambert"
		 -nodeType "builtin_bsdf_mirror" -nodeType "builtin_bsdf_phong" -nodeType "contour_store_function"
		 -nodeType "contour_store_function_simple" -nodeType "contour_contrast_function_levels"
		 -nodeType "contour_contrast_function_simple" -nodeType "contour_shader_simple" -nodeType "contour_shader_silhouette"
		 -nodeType "contour_shader_maxcolor" -nodeType "contour_shader_curvature" -nodeType "contour_shader_factorcolor"
		 -nodeType "contour_shader_depthfade" -nodeType "contour_shader_framefade" -nodeType "contour_shader_layerthinner"
		 -nodeType "contour_shader_widthfromcolor" -nodeType "contour_shader_widthfromlightdir"
		 -nodeType "contour_shader_widthfromlight" -nodeType "contour_shader_combi" -nodeType "contour_only"
		 -nodeType "contour_composite" -nodeType "contour_ps" -nodeType "mi_metallic_paint"
		 -nodeType "mi_metallic_paint_x" -nodeType "mi_bump_flakes" -nodeType "mi_car_paint_phen"
		 -nodeType "mi_metallic_paint_output_mixer" -nodeType "mi_car_paint_phen_x" -nodeType "physical_lens_dof"
		 -nodeType "physical_light" -nodeType "dgs_material" -nodeType "dgs_material_photon"
		 -nodeType "dielectric_material" -nodeType "dielectric_material_photon" -nodeType "oversampling_lens"
		 -nodeType "path_material" -nodeType "parti_volume" -nodeType "parti_volume_photon"
		 -nodeType "transmat" -nodeType "transmat_photon" -nodeType "mip_rayswitch" -nodeType "mip_rayswitch_advanced"
		 -nodeType "mip_rayswitch_environment" -nodeType "mip_card_opacity" -nodeType "mip_motionblur"
		 -nodeType "mip_motion_vector" -nodeType "mip_matteshadow" -nodeType "mip_cameramap"
		 -nodeType "mip_mirrorball" -nodeType "mip_grayball" -nodeType "mip_gamma_gain" -nodeType "mip_render_subset"
		 -nodeType "mip_matteshadow_mtl" -nodeType "mip_binaryproxy" -nodeType "mip_rayswitch_stage"
		 -nodeType "mip_fgshooter" -nodeType "mib_ptex_lookup" -nodeType "misss_physical"
		 -nodeType "misss_physical_phen" -nodeType "misss_fast_shader" -nodeType "misss_fast_shader_x"
		 -nodeType "misss_fast_shader2" -nodeType "misss_fast_shader2_x" -nodeType "misss_skin_specular"
		 -nodeType "misss_lightmap_write" -nodeType "misss_lambert_gamma" -nodeType "misss_call_shader"
		 -nodeType "misss_set_normal" -nodeType "misss_fast_lmap_maya" -nodeType "misss_fast_simple_maya"
		 -nodeType "misss_fast_skin_maya" -nodeType "misss_fast_skin_phen" -nodeType "misss_fast_skin_phen_d"
		 -nodeType "misss_mia_skin2_phen" -nodeType "misss_mia_skin2_phen_d" -nodeType "misss_lightmap_phen"
		 -nodeType "misss_mia_skin2_surface_phen" -nodeType "surfaceSampler" -nodeType "mib_data_bool"
		 -nodeType "mib_data_int" -nodeType "mib_data_scalar" -nodeType "mib_data_vector"
		 -nodeType "mib_data_color" -nodeType "mib_data_string" -nodeType "mib_data_texture"
		 -nodeType "mib_data_shader" -nodeType "mib_data_bool_array" -nodeType "mib_data_int_array"
		 -nodeType "mib_data_scalar_array" -nodeType "mib_data_vector_array" -nodeType "mib_data_color_array"
		 -nodeType "mib_data_string_array" -nodeType "mib_data_texture_array" -nodeType "mib_data_shader_array"
		 -nodeType "mib_data_get_bool" -nodeType "mib_data_get_int" -nodeType "mib_data_get_scalar"
		 -nodeType "mib_data_get_vector" -nodeType "mib_data_get_color" -nodeType "mib_data_get_string"
		 -nodeType "mib_data_get_texture" -nodeType "mib_data_get_shader" -nodeType "mib_data_get_shader_bool"
		 -nodeType "mib_data_get_shader_int" -nodeType "mib_data_get_shader_scalar" -nodeType "mib_data_get_shader_vector"
		 -nodeType "mib_data_get_shader_color" -nodeType "user_ibl_env" -nodeType "user_ibl_rect"
		 -nodeType "mia_material_x_passes" -nodeType "mi_metallic_paint_x_passes" -nodeType "mi_car_paint_phen_x_passes"
		 -nodeType "misss_fast_shader_x_passes" -dataType "byteArray" "Mayatomr" "2014.0 - 3.11.1.4 ";
currentUnit -l meter -a degree -t film;
fileInfo "application" "maya";
fileInfo "product" "Maya 2014";
fileInfo "version" "2014 x64";
fileInfo "cutIdentifier" "201303010241-864206";
fileInfo "osv" "Microsoft Windows 7 Enterprise Edition, 64-bit Windows 7 Service Pack 1 (Build 7601)\n";
createNode transform -s -n "persp";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 52.365104450017043 154.37513576424823 27.624569214222173 ;
	setAttr ".r" -type "double3" -66.938352729602713 66.600000000000179 0 ;
	setAttr ".rp" -type "double3" -2.6646669756215645e-015 -9.752788813205533e-016 0 ;
	setAttr ".rpt" -type "double3" 1.1035674931941003e-015 1.1366659961817076e-016 2.2073086937042496e-015 ;
createNode camera -s -n "perspShape" -p "persp";
	setAttr -k off ".v" no;
	setAttr ".fl" 34.999999999999993;
	setAttr ".fcp" 5000;
	setAttr ".fd" 0.05;
	setAttr ".coi" 165.16113638309938;
	setAttr ".ow" 0.1;
	setAttr ".imn" -type "string" "persp";
	setAttr ".den" -type "string" "persp_depth";
	setAttr ".man" -type "string" "persp_mask";
	setAttr ".hc" -type "string" "viewSet -p %camera";
createNode transform -s -n "top";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 100.10000000000001 0 ;
	setAttr ".r" -type "double3" -89.999999999999986 0 0 ;
createNode camera -s -n "topShape" -p "top";
	setAttr -k off ".v" no;
	setAttr ".rnd" no;
	setAttr ".fcp" 5000;
	setAttr ".fd" 0.05;
	setAttr ".coi" 100.10000000000001;
	setAttr ".ow" 30;
	setAttr ".imn" -type "string" "top";
	setAttr ".den" -type "string" "top_depth";
	setAttr ".man" -type "string" "top_mask";
	setAttr ".hc" -type "string" "viewSet -t %camera";
	setAttr ".o" yes;
createNode transform -s -n "front";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 0 0 100.10000000000001 ;
createNode camera -s -n "frontShape" -p "front";
	setAttr -k off ".v" no;
	setAttr ".rnd" no;
	setAttr ".fcp" 5000;
	setAttr ".fd" 0.05;
	setAttr ".coi" 100.10000000000001;
	setAttr ".ow" 30;
	setAttr ".imn" -type "string" "front";
	setAttr ".den" -type "string" "front_depth";
	setAttr ".man" -type "string" "front_mask";
	setAttr ".hc" -type "string" "viewSet -f %camera";
	setAttr ".o" yes;
createNode transform -s -n "side";
	setAttr ".v" no;
	setAttr ".t" -type "double3" 100.10000000000001 0 0 ;
	setAttr ".r" -type "double3" 0 89.999999999999986 0 ;
createNode camera -s -n "sideShape" -p "side";
	setAttr -k off ".v" no;
	setAttr ".rnd" no;
	setAttr ".fcp" 5000;
	setAttr ".fd" 0.05;
	setAttr ".coi" 100.10000000000001;
	setAttr ".ow" 30;
	setAttr ".imn" -type "string" "side";
	setAttr ".den" -type "string" "side_depth";
	setAttr ".man" -type "string" "side_mask";
	setAttr ".hc" -type "string" "viewSet -s %camera";
	setAttr ".o" yes;
createNode transform -n "pPlane1";
	setAttr ".t" -type "double3" -7.4768158793301387 0 1.0565673907312156 ;
createNode mesh -n "pPlaneShape1" -p "pPlane1";
	setAttr -k off ".v";
	setAttr ".vir" yes;
	setAttr ".vif" yes;
	setAttr ".uvst[0].uvsn" -type "string" "map1";
	setAttr ".cuvs" -type "string" "map1";
	setAttr ".dcol" yes;
	setAttr ".dcc" -type "string" "Ambient+Diffuse";
	setAttr ".ccls" -type "string" "colorSet";
	setAttr ".clst[0].clsn" -type "string" "colorSet";
	setAttr ".covm[0]"  0 1 1;
	setAttr ".cdvm[0]"  0 1 1;
createNode lightLinker -s -n "lightLinker1";
	setAttr -s 2 ".lnk";
	setAttr -s 2 ".slnk";
createNode displayLayerManager -n "layerManager";
createNode displayLayer -n "defaultLayer";
createNode renderLayerManager -n "renderLayerManager";
createNode renderLayer -n "defaultRenderLayer";
	setAttr ".g" yes;
createNode mentalrayItemsList -s -n "mentalrayItemsList";
createNode mentalrayGlobals -s -n "mentalrayGlobals";
createNode mentalrayOptions -s -n "miDefaultOptions";
	addAttr -ci true -m -sn "stringOptions" -ln "stringOptions" -at "compound" -nc 
		3;
	addAttr -ci true -sn "name" -ln "name" -dt "string" -p "stringOptions";
	addAttr -ci true -sn "value" -ln "value" -dt "string" -p "stringOptions";
	addAttr -ci true -sn "type" -ln "type" -dt "string" -p "stringOptions";
	addAttr -ci true -sn "miSamplesQualityR" -ln "miSamplesQualityR" -dv 0.25 -min 0.01 
		-max 9999999.9000000004 -smn 0.1 -smx 2 -at "double";
	addAttr -ci true -sn "miSamplesQualityG" -ln "miSamplesQualityG" -dv 0.25 -min 0.01 
		-max 9999999.9000000004 -smn 0.1 -smx 2 -at "double";
	addAttr -ci true -sn "miSamplesQualityB" -ln "miSamplesQualityB" -dv 0.25 -min 0.01 
		-max 9999999.9000000004 -smn 0.1 -smx 2 -at "double";
	addAttr -ci true -sn "miSamplesQualityA" -ln "miSamplesQualityA" -dv 0.25 -min 0.01 
		-max 9999999.9000000004 -smn 0.1 -smx 2 -at "double";
	addAttr -ci true -sn "miSamplesMin" -ln "miSamplesMin" -dv 1 -min 0.1 -at "double";
	addAttr -ci true -sn "miSamplesMax" -ln "miSamplesMax" -dv 100 -min 0.1 -at "double";
	addAttr -ci true -sn "miSamplesErrorCutoffR" -ln "miSamplesErrorCutoffR" -min 0 
		-max 1 -at "double";
	addAttr -ci true -sn "miSamplesErrorCutoffG" -ln "miSamplesErrorCutoffG" -min 0 
		-max 1 -at "double";
	addAttr -ci true -sn "miSamplesErrorCutoffB" -ln "miSamplesErrorCutoffB" -min 0 
		-max 1 -at "double";
	addAttr -ci true -sn "miSamplesErrorCutoffA" -ln "miSamplesErrorCutoffA" -min 0 
		-max 1 -at "double";
	addAttr -ci true -sn "miSamplesPerObject" -ln "miSamplesPerObject" -min 0 -max 1 
		-at "bool";
	addAttr -ci true -sn "miRastShadingSamples" -ln "miRastShadingSamples" -dv 1 -min 
		0.25 -at "double";
	addAttr -ci true -sn "miRastSamples" -ln "miRastSamples" -dv 3 -min 1 -at "long";
	addAttr -ci true -sn "miContrastAsColor" -ln "miContrastAsColor" -min 0 -max 1 -at "bool";
	addAttr -ci true -sn "miProgMaxTime" -ln "miProgMaxTime" -min 0 -at "long";
	addAttr -ci true -sn "miProgSubsampleSize" -ln "miProgSubsampleSize" -dv 4 -min 
		1 -at "long";
	addAttr -ci true -sn "miTraceCameraMotionVectors" -ln "miTraceCameraMotionVectors" 
		-min 0 -max 1 -at "bool";
	addAttr -ci true -sn "miTraceCameraClip" -ln "miTraceCameraClip" -min 0 -max 1 -at "bool";
	setAttr -s 45 ".stringOptions";
	setAttr ".stringOptions[0].name" -type "string" "rast motion factor";
	setAttr ".stringOptions[0].value" -type "string" "1.0";
	setAttr ".stringOptions[0].type" -type "string" "scalar";
	setAttr ".stringOptions[1].name" -type "string" "rast transparency depth";
	setAttr ".stringOptions[1].value" -type "string" "8";
	setAttr ".stringOptions[1].type" -type "string" "integer";
	setAttr ".stringOptions[2].name" -type "string" "rast useopacity";
	setAttr ".stringOptions[2].value" -type "string" "true";
	setAttr ".stringOptions[2].type" -type "string" "boolean";
	setAttr ".stringOptions[3].name" -type "string" "importon";
	setAttr ".stringOptions[3].value" -type "string" "false";
	setAttr ".stringOptions[3].type" -type "string" "boolean";
	setAttr ".stringOptions[4].name" -type "string" "importon density";
	setAttr ".stringOptions[4].value" -type "string" "1.0";
	setAttr ".stringOptions[4].type" -type "string" "scalar";
	setAttr ".stringOptions[5].name" -type "string" "importon merge";
	setAttr ".stringOptions[5].value" -type "string" "0.0";
	setAttr ".stringOptions[5].type" -type "string" "scalar";
	setAttr ".stringOptions[6].name" -type "string" "importon trace depth";
	setAttr ".stringOptions[6].value" -type "string" "0";
	setAttr ".stringOptions[6].type" -type "string" "integer";
	setAttr ".stringOptions[7].name" -type "string" "importon traverse";
	setAttr ".stringOptions[7].value" -type "string" "true";
	setAttr ".stringOptions[7].type" -type "string" "boolean";
	setAttr ".stringOptions[8].name" -type "string" "shadowmap pixel samples";
	setAttr ".stringOptions[8].value" -type "string" "3";
	setAttr ".stringOptions[8].type" -type "string" "integer";
	setAttr ".stringOptions[9].name" -type "string" "ambient occlusion";
	setAttr ".stringOptions[9].value" -type "string" "false";
	setAttr ".stringOptions[9].type" -type "string" "boolean";
	setAttr ".stringOptions[10].name" -type "string" "ambient occlusion rays";
	setAttr ".stringOptions[10].value" -type "string" "256";
	setAttr ".stringOptions[10].type" -type "string" "integer";
	setAttr ".stringOptions[11].name" -type "string" "ambient occlusion cache";
	setAttr ".stringOptions[11].value" -type "string" "false";
	setAttr ".stringOptions[11].type" -type "string" "boolean";
	setAttr ".stringOptions[12].name" -type "string" "ambient occlusion cache density";
	setAttr ".stringOptions[12].value" -type "string" "1.0";
	setAttr ".stringOptions[12].type" -type "string" "scalar";
	setAttr ".stringOptions[13].name" -type "string" "ambient occlusion cache points";
	setAttr ".stringOptions[13].value" -type "string" "64";
	setAttr ".stringOptions[13].type" -type "string" "integer";
	setAttr ".stringOptions[14].name" -type "string" "irradiance particles";
	setAttr ".stringOptions[14].value" -type "string" "false";
	setAttr ".stringOptions[14].type" -type "string" "boolean";
	setAttr ".stringOptions[15].name" -type "string" "irradiance particles rays";
	setAttr ".stringOptions[15].value" -type "string" "256";
	setAttr ".stringOptions[15].type" -type "string" "integer";
	setAttr ".stringOptions[16].name" -type "string" "irradiance particles interpolate";
	setAttr ".stringOptions[16].value" -type "string" "1";
	setAttr ".stringOptions[16].type" -type "string" "integer";
	setAttr ".stringOptions[17].name" -type "string" "irradiance particles interppoints";
	setAttr ".stringOptions[17].value" -type "string" "64";
	setAttr ".stringOptions[17].type" -type "string" "integer";
	setAttr ".stringOptions[18].name" -type "string" "irradiance particles indirect passes";
	setAttr ".stringOptions[18].value" -type "string" "0";
	setAttr ".stringOptions[18].type" -type "string" "integer";
	setAttr ".stringOptions[19].name" -type "string" "irradiance particles scale";
	setAttr ".stringOptions[19].value" -type "string" "1.0";
	setAttr ".stringOptions[19].type" -type "string" "scalar";
	setAttr ".stringOptions[20].name" -type "string" "irradiance particles env";
	setAttr ".stringOptions[20].value" -type "string" "true";
	setAttr ".stringOptions[20].type" -type "string" "boolean";
	setAttr ".stringOptions[21].name" -type "string" "irradiance particles env rays";
	setAttr ".stringOptions[21].value" -type "string" "256";
	setAttr ".stringOptions[21].type" -type "string" "integer";
	setAttr ".stringOptions[22].name" -type "string" "irradiance particles env scale";
	setAttr ".stringOptions[22].value" -type "string" "1";
	setAttr ".stringOptions[22].type" -type "string" "integer";
	setAttr ".stringOptions[23].name" -type "string" "irradiance particles rebuild";
	setAttr ".stringOptions[23].value" -type "string" "true";
	setAttr ".stringOptions[23].type" -type "string" "boolean";
	setAttr ".stringOptions[24].name" -type "string" "irradiance particles file";
	setAttr ".stringOptions[24].value" -type "string" "";
	setAttr ".stringOptions[24].type" -type "string" "string";
	setAttr ".stringOptions[25].name" -type "string" "geom displace motion factor";
	setAttr ".stringOptions[25].value" -type "string" "1.0";
	setAttr ".stringOptions[25].type" -type "string" "scalar";
	setAttr ".stringOptions[26].name" -type "string" "contrast all buffers";
	setAttr ".stringOptions[26].value" -type "string" "true";
	setAttr ".stringOptions[26].type" -type "string" "boolean";
	setAttr ".stringOptions[27].name" -type "string" "finalgather normal tolerance";
	setAttr ".stringOptions[27].value" -type "string" "25.842";
	setAttr ".stringOptions[27].type" -type "string" "scalar";
	setAttr ".stringOptions[28].name" -type "string" "trace camera clip";
	setAttr ".stringOptions[28].value" -type "string" "false";
	setAttr ".stringOptions[28].type" -type "string" "boolean";
	setAttr ".stringOptions[29].name" -type "string" "unified sampling";
	setAttr ".stringOptions[29].value" -type "string" "true";
	setAttr ".stringOptions[29].type" -type "string" "boolean";
	setAttr ".stringOptions[30].name" -type "string" "samples quality";
	setAttr ".stringOptions[30].value" -type "string" "0.5 0.5 0.5 0.5";
	setAttr ".stringOptions[30].type" -type "string" "color";
	setAttr ".stringOptions[31].name" -type "string" "samples min";
	setAttr ".stringOptions[31].value" -type "string" "1.0";
	setAttr ".stringOptions[31].type" -type "string" "scalar";
	setAttr ".stringOptions[32].name" -type "string" "samples max";
	setAttr ".stringOptions[32].value" -type "string" "100.0";
	setAttr ".stringOptions[32].type" -type "string" "scalar";
	setAttr ".stringOptions[33].name" -type "string" "samples error cutoff";
	setAttr ".stringOptions[33].value" -type "string" "0.0 0.0 0.0 0.0";
	setAttr ".stringOptions[33].type" -type "string" "color";
	setAttr ".stringOptions[34].name" -type "string" "samples per object";
	setAttr ".stringOptions[34].value" -type "string" "false";
	setAttr ".stringOptions[34].type" -type "string" "boolean";
	setAttr ".stringOptions[35].name" -type "string" "progressive";
	setAttr ".stringOptions[35].value" -type "string" "false";
	setAttr ".stringOptions[35].type" -type "string" "boolean";
	setAttr ".stringOptions[36].name" -type "string" "progressive max time";
	setAttr ".stringOptions[36].value" -type "string" "0";
	setAttr ".stringOptions[36].type" -type "string" "integer";
	setAttr ".stringOptions[37].name" -type "string" "progressive subsampling size";
	setAttr ".stringOptions[37].value" -type "string" "1";
	setAttr ".stringOptions[37].type" -type "string" "integer";
	setAttr ".stringOptions[38].name" -type "string" "iray";
	setAttr ".stringOptions[38].value" -type "string" "false";
	setAttr ".stringOptions[38].type" -type "string" "boolean";
	setAttr ".stringOptions[39].name" -type "string" "light relative scale";
	setAttr ".stringOptions[39].value" -type "string" "0.31831";
	setAttr ".stringOptions[39].type" -type "string" "scalar";
	setAttr ".stringOptions[40].name" -type "string" "trace camera motion vectors";
	setAttr ".stringOptions[40].value" -type "string" "false";
	setAttr ".stringOptions[40].type" -type "string" "boolean";
	setAttr ".stringOptions[41].name" -type "string" "ray differentials";
	setAttr ".stringOptions[41].value" -type "string" "true";
	setAttr ".stringOptions[41].type" -type "string" "boolean";
	setAttr ".stringOptions[42].name" -type "string" "environment lighting mode";
	setAttr ".stringOptions[42].value" -type "string" "off";
	setAttr ".stringOptions[42].type" -type "string" "string";
	setAttr ".stringOptions[43].name" -type "string" "environment lighting quality";
	setAttr ".stringOptions[43].value" -type "string" "0.167";
	setAttr ".stringOptions[43].type" -type "string" "scalar";
	setAttr ".stringOptions[44].name" -type "string" "environment lighting shadow";
	setAttr ".stringOptions[44].value" -type "string" "transparent";
	setAttr ".stringOptions[44].type" -type "string" "string";
createNode mentalrayFramebuffer -s -n "miDefaultFramebuffer";
createNode polyPlane -n "polyPlane1";
	setAttr ".w" 24.741573488731493;
	setAttr ".h" 17.935206566065563;
	setAttr ".sw" 37;
	setAttr ".sh" 37;
	setAttr ".cuv" 2;
createNode createColorSet -n "createColorSet1";
	setAttr ".colos" -type "string" "colorSet";
	setAttr ".clam" no;
createNode polyColorPerVertex -n "polyColorPerVertex1";
	setAttr ".uopa" yes;
	setAttr -s 102 ".vclr";
	setAttr -s 4 ".vclr[351].vfcl";
	setAttr ".vclr[351].vfcl[304].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[351].vfcl[305].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[351].vfcl[341].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[351].vfcl[342].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[352].vfcl";
	setAttr ".vclr[352].vfcl[305].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[352].vfcl[306].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[352].vfcl[342].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[352].vfcl[343].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[387].vfcl";
	setAttr ".vclr[387].vfcl[339].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[387].vfcl[340].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[387].vfcl[376].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[387].vfcl[377].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[388].vfcl";
	setAttr ".vclr[388].vfcl[340].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[388].vfcl[341].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[388].vfcl[377].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[388].vfcl[378].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[389].vfcl";
	setAttr ".vclr[389].vfcl[341].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[389].vfcl[342].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[389].vfcl[378].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[389].vfcl[379].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[390].vfcl";
	setAttr ".vclr[390].vfcl[342].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[390].vfcl[343].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[390].vfcl[379].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[390].vfcl[380].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[391].vfcl";
	setAttr ".vclr[391].vfcl[343].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[391].vfcl[344].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[391].vfcl[380].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[391].vfcl[381].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[392].vfcl";
	setAttr ".vclr[392].vfcl[344].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[392].vfcl[345].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[392].vfcl[381].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[392].vfcl[382].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[424].vfcl";
	setAttr ".vclr[424].vfcl[375].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[424].vfcl[376].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[424].vfcl[412].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[424].vfcl[413].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[425].vfcl";
	setAttr ".vclr[425].vfcl[376].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[425].vfcl[377].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[425].vfcl[413].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[425].vfcl[414].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[426].vfcl";
	setAttr ".vclr[426].vfcl[377].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[426].vfcl[378].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[426].vfcl[414].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[426].vfcl[415].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[427].vfcl";
	setAttr ".vclr[427].vfcl[378].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[427].vfcl[379].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[427].vfcl[415].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[427].vfcl[416].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[428].vfcl";
	setAttr ".vclr[428].vfcl[379].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[428].vfcl[380].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[428].vfcl[416].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[428].vfcl[417].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[429].vfcl";
	setAttr ".vclr[429].vfcl[380].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[429].vfcl[381].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[429].vfcl[417].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[429].vfcl[418].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[430].vfcl";
	setAttr ".vclr[430].vfcl[381].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[430].vfcl[382].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[430].vfcl[418].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[430].vfcl[419].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[431].vfcl";
	setAttr ".vclr[431].vfcl[382].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[431].vfcl[383].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[431].vfcl[419].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[431].vfcl[420].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[461].vfcl";
	setAttr ".vclr[461].vfcl[411].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[461].vfcl[412].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[461].vfcl[448].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[461].vfcl[449].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[462].vfcl";
	setAttr ".vclr[462].vfcl[412].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[462].vfcl[413].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[462].vfcl[449].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[462].vfcl[450].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[463].vfcl";
	setAttr ".vclr[463].vfcl[413].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[463].vfcl[414].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[463].vfcl[450].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[463].vfcl[451].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[464].vfcl";
	setAttr ".vclr[464].vfcl[414].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[464].vfcl[415].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[464].vfcl[451].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[464].vfcl[452].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[465].vfcl";
	setAttr ".vclr[465].vfcl[415].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[465].vfcl[416].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[465].vfcl[452].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[465].vfcl[453].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[466].vfcl";
	setAttr ".vclr[466].vfcl[416].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[466].vfcl[417].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[466].vfcl[453].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[466].vfcl[454].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[467].vfcl";
	setAttr ".vclr[467].vfcl[417].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[467].vfcl[418].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[467].vfcl[454].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[467].vfcl[455].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[468].vfcl";
	setAttr ".vclr[468].vfcl[418].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[468].vfcl[419].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[468].vfcl[455].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[468].vfcl[456].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[469].vfcl";
	setAttr ".vclr[469].vfcl[419].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[469].vfcl[420].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[469].vfcl[456].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[469].vfcl[457].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[499].vfcl";
	setAttr ".vclr[499].vfcl[448].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[499].vfcl[449].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[499].vfcl[485].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[499].vfcl[486].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[500].vfcl";
	setAttr ".vclr[500].vfcl[449].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[500].vfcl[450].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[500].vfcl[486].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[500].vfcl[487].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[501].vfcl";
	setAttr ".vclr[501].vfcl[450].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[501].vfcl[451].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[501].vfcl[487].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[501].vfcl[488].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[502].vfcl";
	setAttr ".vclr[502].vfcl[451].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[502].vfcl[452].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[502].vfcl[488].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[502].vfcl[489].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[503].vfcl";
	setAttr ".vclr[503].vfcl[452].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[503].vfcl[453].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[503].vfcl[489].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[503].vfcl[490].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[504].vfcl";
	setAttr ".vclr[504].vfcl[453].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[504].vfcl[454].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[504].vfcl[490].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[504].vfcl[491].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[505].vfcl";
	setAttr ".vclr[505].vfcl[454].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[505].vfcl[455].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[505].vfcl[491].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[505].vfcl[492].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[506].vfcl";
	setAttr ".vclr[506].vfcl[455].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[506].vfcl[456].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[506].vfcl[492].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[506].vfcl[493].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[507].vfcl";
	setAttr ".vclr[507].vfcl[456].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[507].vfcl[457].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[507].vfcl[493].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[507].vfcl[494].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[508].vfcl";
	setAttr ".vclr[508].vfcl[457].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[508].vfcl[458].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[508].vfcl[494].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[508].vfcl[495].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[537].vfcl";
	setAttr ".vclr[537].vfcl[485].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[537].vfcl[486].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[537].vfcl[522].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[537].vfcl[523].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[538].vfcl";
	setAttr ".vclr[538].vfcl[486].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[538].vfcl[487].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[538].vfcl[523].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[538].vfcl[524].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[539].vfcl";
	setAttr ".vclr[539].vfcl[487].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[539].vfcl[488].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[539].vfcl[524].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[539].vfcl[525].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[540].vfcl";
	setAttr ".vclr[540].vfcl[488].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[540].vfcl[489].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[540].vfcl[525].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[540].vfcl[526].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[541].vfcl";
	setAttr ".vclr[541].vfcl[489].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[541].vfcl[490].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[541].vfcl[526].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[541].vfcl[527].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[542].vfcl";
	setAttr ".vclr[542].vfcl[490].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[542].vfcl[491].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[542].vfcl[527].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[542].vfcl[528].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[543].vfcl";
	setAttr ".vclr[543].vfcl[491].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[543].vfcl[492].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[543].vfcl[528].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[543].vfcl[529].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[544].vfcl";
	setAttr ".vclr[544].vfcl[492].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[544].vfcl[493].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[544].vfcl[529].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[544].vfcl[530].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[545].vfcl";
	setAttr ".vclr[545].vfcl[493].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[545].vfcl[494].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[545].vfcl[530].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[545].vfcl[531].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[546].vfcl";
	setAttr ".vclr[546].vfcl[494].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[546].vfcl[495].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[546].vfcl[531].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[546].vfcl[532].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[574].vfcl";
	setAttr ".vclr[574].vfcl[521].frgb" -type "float3" 0.95294118 0 0 ;
	setAttr ".vclr[574].vfcl[522].frgb" -type "float3" 0.95294118 0 0 ;
	setAttr ".vclr[574].vfcl[558].frgb" -type "float3" 0.95294118 0 0 ;
	setAttr ".vclr[574].vfcl[559].frgb" -type "float3" 0.95294118 0 0 ;
	setAttr -s 4 ".vclr[575].vfcl";
	setAttr ".vclr[575].vfcl[522].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[575].vfcl[523].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[575].vfcl[559].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[575].vfcl[560].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[576].vfcl";
	setAttr ".vclr[576].vfcl[523].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[576].vfcl[524].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[576].vfcl[560].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[576].vfcl[561].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[577].vfcl";
	setAttr ".vclr[577].vfcl[524].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[577].vfcl[525].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[577].vfcl[561].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[577].vfcl[562].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[578].vfcl";
	setAttr ".vclr[578].vfcl[525].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[578].vfcl[526].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[578].vfcl[562].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[578].vfcl[563].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[579].vfcl";
	setAttr ".vclr[579].vfcl[526].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[579].vfcl[527].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[579].vfcl[563].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[579].vfcl[564].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[580].vfcl";
	setAttr ".vclr[580].vfcl[527].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[580].vfcl[528].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[580].vfcl[564].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[580].vfcl[565].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[581].vfcl";
	setAttr ".vclr[581].vfcl[528].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[581].vfcl[529].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[581].vfcl[565].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[581].vfcl[566].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[582].vfcl";
	setAttr ".vclr[582].vfcl[529].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[582].vfcl[530].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[582].vfcl[566].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[582].vfcl[567].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[583].vfcl";
	setAttr ".vclr[583].vfcl[530].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[583].vfcl[531].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[583].vfcl[567].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[583].vfcl[568].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[584].vfcl";
	setAttr ".vclr[584].vfcl[531].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[584].vfcl[532].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[584].vfcl[568].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[584].vfcl[569].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[613].vfcl";
	setAttr ".vclr[613].vfcl[559].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[613].vfcl[560].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[613].vfcl[596].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[613].vfcl[597].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[614].vfcl";
	setAttr ".vclr[614].vfcl[560].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[614].vfcl[561].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[614].vfcl[597].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[614].vfcl[598].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[615].vfcl";
	setAttr ".vclr[615].vfcl[561].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[615].vfcl[562].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[615].vfcl[598].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[615].vfcl[599].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[616].vfcl";
	setAttr ".vclr[616].vfcl[562].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[616].vfcl[563].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[616].vfcl[599].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[616].vfcl[600].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[617].vfcl";
	setAttr ".vclr[617].vfcl[563].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[617].vfcl[564].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[617].vfcl[600].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[617].vfcl[601].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[618].vfcl";
	setAttr ".vclr[618].vfcl[564].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[618].vfcl[565].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[618].vfcl[601].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[618].vfcl[602].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[619].vfcl";
	setAttr ".vclr[619].vfcl[565].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[619].vfcl[566].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[619].vfcl[602].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[619].vfcl[603].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[620].vfcl";
	setAttr ".vclr[620].vfcl[566].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[620].vfcl[567].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[620].vfcl[603].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[620].vfcl[604].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[621].vfcl";
	setAttr ".vclr[621].vfcl[567].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[621].vfcl[568].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[621].vfcl[604].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[621].vfcl[605].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[622].vfcl";
	setAttr ".vclr[622].vfcl[568].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[622].vfcl[569].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[622].vfcl[605].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[622].vfcl[606].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[651].vfcl";
	setAttr ".vclr[651].vfcl[596].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[651].vfcl[597].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[651].vfcl[633].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[651].vfcl[634].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[652].vfcl";
	setAttr ".vclr[652].vfcl[597].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[652].vfcl[598].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[652].vfcl[634].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[652].vfcl[635].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[653].vfcl";
	setAttr ".vclr[653].vfcl[598].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[653].vfcl[599].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[653].vfcl[635].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[653].vfcl[636].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[654].vfcl";
	setAttr ".vclr[654].vfcl[599].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[654].vfcl[600].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[654].vfcl[636].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[654].vfcl[637].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[655].vfcl";
	setAttr ".vclr[655].vfcl[600].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[655].vfcl[601].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[655].vfcl[637].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[655].vfcl[638].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[656].vfcl";
	setAttr ".vclr[656].vfcl[601].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[656].vfcl[602].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[656].vfcl[638].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[656].vfcl[639].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[657].vfcl";
	setAttr ".vclr[657].vfcl[602].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[657].vfcl[603].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[657].vfcl[639].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[657].vfcl[640].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[658].vfcl";
	setAttr ".vclr[658].vfcl[603].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[658].vfcl[604].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[658].vfcl[640].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[658].vfcl[641].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[659].vfcl";
	setAttr ".vclr[659].vfcl[604].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[659].vfcl[605].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[659].vfcl[641].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[659].vfcl[642].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[660].vfcl";
	setAttr ".vclr[660].vfcl[605].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[660].vfcl[606].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[660].vfcl[642].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[660].vfcl[643].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[689].vfcl";
	setAttr ".vclr[689].vfcl[633].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[689].vfcl[634].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[689].vfcl[670].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[689].vfcl[671].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[690].vfcl";
	setAttr ".vclr[690].vfcl[634].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[690].vfcl[635].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[690].vfcl[671].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[690].vfcl[672].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[691].vfcl";
	setAttr ".vclr[691].vfcl[635].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[691].vfcl[636].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[691].vfcl[672].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[691].vfcl[673].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[692].vfcl";
	setAttr ".vclr[692].vfcl[636].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[692].vfcl[637].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[692].vfcl[673].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[692].vfcl[674].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[693].vfcl";
	setAttr ".vclr[693].vfcl[637].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[693].vfcl[638].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[693].vfcl[674].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[693].vfcl[675].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[694].vfcl";
	setAttr ".vclr[694].vfcl[638].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[694].vfcl[639].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[694].vfcl[675].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[694].vfcl[676].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[695].vfcl";
	setAttr ".vclr[695].vfcl[639].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[695].vfcl[640].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[695].vfcl[676].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[695].vfcl[677].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[696].vfcl";
	setAttr ".vclr[696].vfcl[640].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[696].vfcl[641].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[696].vfcl[677].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[696].vfcl[678].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[697].vfcl";
	setAttr ".vclr[697].vfcl[641].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[697].vfcl[642].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[697].vfcl[678].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[697].vfcl[679].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[698].vfcl";
	setAttr ".vclr[698].vfcl[642].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[698].vfcl[643].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[698].vfcl[679].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[698].vfcl[680].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[728].vfcl";
	setAttr ".vclr[728].vfcl[671].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[728].vfcl[672].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[728].vfcl[708].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[728].vfcl[709].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[729].vfcl";
	setAttr ".vclr[729].vfcl[672].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[729].vfcl[673].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[729].vfcl[709].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[729].vfcl[710].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[730].vfcl";
	setAttr ".vclr[730].vfcl[673].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[730].vfcl[674].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[730].vfcl[710].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[730].vfcl[711].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[731].vfcl";
	setAttr ".vclr[731].vfcl[674].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[731].vfcl[675].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[731].vfcl[711].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[731].vfcl[712].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[732].vfcl";
	setAttr ".vclr[732].vfcl[675].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[732].vfcl[676].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[732].vfcl[712].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[732].vfcl[713].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[733].vfcl";
	setAttr ".vclr[733].vfcl[676].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[733].vfcl[677].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[733].vfcl[713].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[733].vfcl[714].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[734].vfcl";
	setAttr ".vclr[734].vfcl[677].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[734].vfcl[678].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[734].vfcl[714].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[734].vfcl[715].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[735].vfcl";
	setAttr ".vclr[735].vfcl[678].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[735].vfcl[679].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[735].vfcl[715].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[735].vfcl[716].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[767].vfcl";
	setAttr ".vclr[767].vfcl[709].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[767].vfcl[710].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[767].vfcl[746].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[767].vfcl[747].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[768].vfcl";
	setAttr ".vclr[768].vfcl[710].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[768].vfcl[711].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[768].vfcl[747].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[768].vfcl[748].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[769].vfcl";
	setAttr ".vclr[769].vfcl[711].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[769].vfcl[712].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[769].vfcl[748].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[769].vfcl[749].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[770].vfcl";
	setAttr ".vclr[770].vfcl[712].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[770].vfcl[713].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[770].vfcl[749].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[770].vfcl[750].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[771].vfcl";
	setAttr ".vclr[771].vfcl[713].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[771].vfcl[714].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[771].vfcl[750].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[771].vfcl[751].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[772].vfcl";
	setAttr ".vclr[772].vfcl[714].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[772].vfcl[715].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[772].vfcl[751].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[772].vfcl[752].frgb" -type "float3" 1 0 0 ;
	setAttr -s 4 ".vclr[808].vfcl";
	setAttr ".vclr[808].vfcl[749].frgb" -type "float3" 0.90980393 0 0 ;
	setAttr ".vclr[808].vfcl[750].frgb" -type "float3" 0.90980393 0 0 ;
	setAttr ".vclr[808].vfcl[786].frgb" -type "float3" 0.90980393 0 0 ;
	setAttr ".vclr[808].vfcl[787].frgb" -type "float3" 0.90980393 0 0 ;
	setAttr -s 4 ".vclr[809].vfcl";
	setAttr ".vclr[809].vfcl[750].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[809].vfcl[751].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[809].vfcl[787].frgb" -type "float3" 1 0 0 ;
	setAttr ".vclr[809].vfcl[788].frgb" -type "float3" 1 0 0 ;
	setAttr ".cn" -type "string" "colorSet";
	setAttr ".clam" no;
createNode script -n "uiConfigurationScriptNode";
	setAttr ".b" -type "string" (
		"// Maya Mel UI Configuration File.\n//\n//  This script is machine generated.  Edit at your own risk.\n//\n//\n\nglobal string $gMainPane;\nif (`paneLayout -exists $gMainPane`) {\n\n\tglobal int $gUseScenePanelConfig;\n\tint    $useSceneConfig = $gUseScenePanelConfig;\n\tint    $menusOkayInPanels = `optionVar -q allowMenusInPanels`;\tint    $nVisPanes = `paneLayout -q -nvp $gMainPane`;\n\tint    $nPanes = 0;\n\tstring $editorName;\n\tstring $panelName;\n\tstring $itemFilterName;\n\tstring $panelConfig;\n\n\t//\n\t//  get current state of the UI\n\t//\n\tsceneUIReplacement -update $gMainPane;\n\n\t$panelName = `sceneUIReplacement -getNextPanel \"modelPanel\" (localizedPanelLabel(\"Top View\")) `;\n\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `modelPanel -unParent -l (localizedPanelLabel(\"Top View\")) -mbv $menusOkayInPanels `;\n\t\t\t$editorName = $panelName;\n            modelEditor -e \n                -camera \"top\" \n                -useInteractiveMode 0\n                -displayLights \"default\" \n                -displayAppearance \"wireframe\" \n"
		+ "                -activeOnly 0\n                -ignorePanZoom 0\n                -wireframeOnShaded 0\n                -headsUpDisplay 1\n                -selectionHiliteDisplay 1\n                -useDefaultMaterial 0\n                -bufferMode \"double\" \n                -twoSidedLighting 1\n                -backfaceCulling 1\n                -xray 0\n                -jointXray 0\n                -activeComponentsXray 0\n                -displayTextures 0\n                -smoothWireframe 0\n                -lineWidth 1\n                -textureAnisotropic 0\n                -textureHilight 1\n                -textureSampling 2\n                -textureDisplay \"modulate\" \n                -textureMaxSize 16384\n                -fogging 0\n                -fogSource \"fragment\" \n                -fogMode \"linear\" \n                -fogStart 0\n                -fogEnd 100\n                -fogDensity 0.1\n                -fogColor 0.5 0.5 0.5 1 \n                -maxConstantTransparency 1\n                -rendererName \"base_OpenGL_Renderer\" \n"
		+ "                -objectFilterShowInHUD 1\n                -isFiltered 0\n                -colorResolution 256 256 \n                -bumpResolution 512 512 \n                -textureCompression 0\n                -transparencyAlgorithm \"perPolygonSort\" \n                -transpInShadows 0\n                -cullingOverride \"none\" \n                -lowQualityLighting 0\n                -maximumNumHardwareLights 1\n                -occlusionCulling 0\n                -shadingModel 0\n                -useBaseRenderer 0\n                -useReducedRenderer 0\n                -smallObjectCulling 0\n                -smallObjectThreshold -1 \n                -interactiveDisableShadows 0\n                -interactiveBackFaceCull 0\n                -sortTransparent 1\n                -nurbsCurves 1\n                -nurbsSurfaces 1\n                -polymeshes 1\n                -subdivSurfaces 1\n                -planes 1\n                -lights 1\n                -cameras 1\n                -controlVertices 1\n                -hulls 1\n                -grid 1\n"
		+ "                -imagePlane 1\n                -joints 1\n                -ikHandles 1\n                -deformers 1\n                -dynamics 1\n                -fluids 1\n                -hairSystems 1\n                -follicles 1\n                -nCloths 1\n                -nParticles 1\n                -nRigids 1\n                -dynamicConstraints 1\n                -locators 1\n                -manipulators 1\n                -pluginShapes 1\n                -dimensions 1\n                -handles 1\n                -pivots 1\n                -textures 1\n                -strokes 1\n                -motionTrails 1\n                -clipGhosts 1\n                -greasePencils 1\n                -shadows 0\n                $editorName;\n            modelEditor -e -viewSelected 0 $editorName;\n            modelEditor -e \n                -pluginObjects \"gpuCacheDisplayFilter\" 1 \n                $editorName;\n\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n\t\tmodelPanel -edit -l (localizedPanelLabel(\"Top View\")) -mbv $menusOkayInPanels  $panelName;\n"
		+ "\t\t$editorName = $panelName;\n        modelEditor -e \n            -camera \"top\" \n            -useInteractiveMode 0\n            -displayLights \"default\" \n            -displayAppearance \"wireframe\" \n            -activeOnly 0\n            -ignorePanZoom 0\n            -wireframeOnShaded 0\n            -headsUpDisplay 1\n            -selectionHiliteDisplay 1\n            -useDefaultMaterial 0\n            -bufferMode \"double\" \n            -twoSidedLighting 1\n            -backfaceCulling 1\n            -xray 0\n            -jointXray 0\n            -activeComponentsXray 0\n            -displayTextures 0\n            -smoothWireframe 0\n            -lineWidth 1\n            -textureAnisotropic 0\n            -textureHilight 1\n            -textureSampling 2\n            -textureDisplay \"modulate\" \n            -textureMaxSize 16384\n            -fogging 0\n            -fogSource \"fragment\" \n            -fogMode \"linear\" \n            -fogStart 0\n            -fogEnd 100\n            -fogDensity 0.1\n            -fogColor 0.5 0.5 0.5 1 \n            -maxConstantTransparency 1\n"
		+ "            -rendererName \"base_OpenGL_Renderer\" \n            -objectFilterShowInHUD 1\n            -isFiltered 0\n            -colorResolution 256 256 \n            -bumpResolution 512 512 \n            -textureCompression 0\n            -transparencyAlgorithm \"perPolygonSort\" \n            -transpInShadows 0\n            -cullingOverride \"none\" \n            -lowQualityLighting 0\n            -maximumNumHardwareLights 1\n            -occlusionCulling 0\n            -shadingModel 0\n            -useBaseRenderer 0\n            -useReducedRenderer 0\n            -smallObjectCulling 0\n            -smallObjectThreshold -1 \n            -interactiveDisableShadows 0\n            -interactiveBackFaceCull 0\n            -sortTransparent 1\n            -nurbsCurves 1\n            -nurbsSurfaces 1\n            -polymeshes 1\n            -subdivSurfaces 1\n            -planes 1\n            -lights 1\n            -cameras 1\n            -controlVertices 1\n            -hulls 1\n            -grid 1\n            -imagePlane 1\n            -joints 1\n            -ikHandles 1\n"
		+ "            -deformers 1\n            -dynamics 1\n            -fluids 1\n            -hairSystems 1\n            -follicles 1\n            -nCloths 1\n            -nParticles 1\n            -nRigids 1\n            -dynamicConstraints 1\n            -locators 1\n            -manipulators 1\n            -pluginShapes 1\n            -dimensions 1\n            -handles 1\n            -pivots 1\n            -textures 1\n            -strokes 1\n            -motionTrails 1\n            -clipGhosts 1\n            -greasePencils 1\n            -shadows 0\n            $editorName;\n        modelEditor -e -viewSelected 0 $editorName;\n        modelEditor -e \n            -pluginObjects \"gpuCacheDisplayFilter\" 1 \n            $editorName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextPanel \"modelPanel\" (localizedPanelLabel(\"Side View\")) `;\n\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `modelPanel -unParent -l (localizedPanelLabel(\"Side View\")) -mbv $menusOkayInPanels `;\n"
		+ "\t\t\t$editorName = $panelName;\n            modelEditor -e \n                -camera \"side\" \n                -useInteractiveMode 0\n                -displayLights \"default\" \n                -displayAppearance \"wireframe\" \n                -activeOnly 0\n                -ignorePanZoom 0\n                -wireframeOnShaded 0\n                -headsUpDisplay 1\n                -selectionHiliteDisplay 1\n                -useDefaultMaterial 0\n                -bufferMode \"double\" \n                -twoSidedLighting 1\n                -backfaceCulling 1\n                -xray 0\n                -jointXray 0\n                -activeComponentsXray 0\n                -displayTextures 0\n                -smoothWireframe 0\n                -lineWidth 1\n                -textureAnisotropic 0\n                -textureHilight 1\n                -textureSampling 2\n                -textureDisplay \"modulate\" \n                -textureMaxSize 16384\n                -fogging 0\n                -fogSource \"fragment\" \n                -fogMode \"linear\" \n                -fogStart 0\n"
		+ "                -fogEnd 100\n                -fogDensity 0.1\n                -fogColor 0.5 0.5 0.5 1 \n                -maxConstantTransparency 1\n                -rendererName \"base_OpenGL_Renderer\" \n                -objectFilterShowInHUD 1\n                -isFiltered 0\n                -colorResolution 256 256 \n                -bumpResolution 512 512 \n                -textureCompression 0\n                -transparencyAlgorithm \"perPolygonSort\" \n                -transpInShadows 0\n                -cullingOverride \"none\" \n                -lowQualityLighting 0\n                -maximumNumHardwareLights 1\n                -occlusionCulling 0\n                -shadingModel 0\n                -useBaseRenderer 0\n                -useReducedRenderer 0\n                -smallObjectCulling 0\n                -smallObjectThreshold -1 \n                -interactiveDisableShadows 0\n                -interactiveBackFaceCull 0\n                -sortTransparent 1\n                -nurbsCurves 1\n                -nurbsSurfaces 1\n                -polymeshes 1\n"
		+ "                -subdivSurfaces 1\n                -planes 1\n                -lights 1\n                -cameras 1\n                -controlVertices 1\n                -hulls 1\n                -grid 1\n                -imagePlane 1\n                -joints 1\n                -ikHandles 1\n                -deformers 1\n                -dynamics 1\n                -fluids 1\n                -hairSystems 1\n                -follicles 1\n                -nCloths 1\n                -nParticles 1\n                -nRigids 1\n                -dynamicConstraints 1\n                -locators 1\n                -manipulators 1\n                -pluginShapes 1\n                -dimensions 1\n                -handles 1\n                -pivots 1\n                -textures 1\n                -strokes 1\n                -motionTrails 1\n                -clipGhosts 1\n                -greasePencils 1\n                -shadows 0\n                $editorName;\n            modelEditor -e -viewSelected 0 $editorName;\n            modelEditor -e \n                -pluginObjects \"gpuCacheDisplayFilter\" 1 \n"
		+ "                $editorName;\n\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n\t\tmodelPanel -edit -l (localizedPanelLabel(\"Side View\")) -mbv $menusOkayInPanels  $panelName;\n\t\t$editorName = $panelName;\n        modelEditor -e \n            -camera \"side\" \n            -useInteractiveMode 0\n            -displayLights \"default\" \n            -displayAppearance \"wireframe\" \n            -activeOnly 0\n            -ignorePanZoom 0\n            -wireframeOnShaded 0\n            -headsUpDisplay 1\n            -selectionHiliteDisplay 1\n            -useDefaultMaterial 0\n            -bufferMode \"double\" \n            -twoSidedLighting 1\n            -backfaceCulling 1\n            -xray 0\n            -jointXray 0\n            -activeComponentsXray 0\n            -displayTextures 0\n            -smoothWireframe 0\n            -lineWidth 1\n            -textureAnisotropic 0\n            -textureHilight 1\n            -textureSampling 2\n            -textureDisplay \"modulate\" \n            -textureMaxSize 16384\n            -fogging 0\n            -fogSource \"fragment\" \n"
		+ "            -fogMode \"linear\" \n            -fogStart 0\n            -fogEnd 100\n            -fogDensity 0.1\n            -fogColor 0.5 0.5 0.5 1 \n            -maxConstantTransparency 1\n            -rendererName \"base_OpenGL_Renderer\" \n            -objectFilterShowInHUD 1\n            -isFiltered 0\n            -colorResolution 256 256 \n            -bumpResolution 512 512 \n            -textureCompression 0\n            -transparencyAlgorithm \"perPolygonSort\" \n            -transpInShadows 0\n            -cullingOverride \"none\" \n            -lowQualityLighting 0\n            -maximumNumHardwareLights 1\n            -occlusionCulling 0\n            -shadingModel 0\n            -useBaseRenderer 0\n            -useReducedRenderer 0\n            -smallObjectCulling 0\n            -smallObjectThreshold -1 \n            -interactiveDisableShadows 0\n            -interactiveBackFaceCull 0\n            -sortTransparent 1\n            -nurbsCurves 1\n            -nurbsSurfaces 1\n            -polymeshes 1\n            -subdivSurfaces 1\n            -planes 1\n"
		+ "            -lights 1\n            -cameras 1\n            -controlVertices 1\n            -hulls 1\n            -grid 1\n            -imagePlane 1\n            -joints 1\n            -ikHandles 1\n            -deformers 1\n            -dynamics 1\n            -fluids 1\n            -hairSystems 1\n            -follicles 1\n            -nCloths 1\n            -nParticles 1\n            -nRigids 1\n            -dynamicConstraints 1\n            -locators 1\n            -manipulators 1\n            -pluginShapes 1\n            -dimensions 1\n            -handles 1\n            -pivots 1\n            -textures 1\n            -strokes 1\n            -motionTrails 1\n            -clipGhosts 1\n            -greasePencils 1\n            -shadows 0\n            $editorName;\n        modelEditor -e -viewSelected 0 $editorName;\n        modelEditor -e \n            -pluginObjects \"gpuCacheDisplayFilter\" 1 \n            $editorName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextPanel \"modelPanel\" (localizedPanelLabel(\"Front View\")) `;\n"
		+ "\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `modelPanel -unParent -l (localizedPanelLabel(\"Front View\")) -mbv $menusOkayInPanels `;\n\t\t\t$editorName = $panelName;\n            modelEditor -e \n                -camera \"front\" \n                -useInteractiveMode 0\n                -displayLights \"default\" \n                -displayAppearance \"wireframe\" \n                -activeOnly 0\n                -ignorePanZoom 0\n                -wireframeOnShaded 0\n                -headsUpDisplay 1\n                -selectionHiliteDisplay 1\n                -useDefaultMaterial 0\n                -bufferMode \"double\" \n                -twoSidedLighting 1\n                -backfaceCulling 1\n                -xray 0\n                -jointXray 0\n                -activeComponentsXray 0\n                -displayTextures 0\n                -smoothWireframe 0\n                -lineWidth 1\n                -textureAnisotropic 0\n                -textureHilight 1\n                -textureSampling 2\n                -textureDisplay \"modulate\" \n"
		+ "                -textureMaxSize 16384\n                -fogging 0\n                -fogSource \"fragment\" \n                -fogMode \"linear\" \n                -fogStart 0\n                -fogEnd 100\n                -fogDensity 0.1\n                -fogColor 0.5 0.5 0.5 1 \n                -maxConstantTransparency 1\n                -rendererName \"base_OpenGL_Renderer\" \n                -objectFilterShowInHUD 1\n                -isFiltered 0\n                -colorResolution 256 256 \n                -bumpResolution 512 512 \n                -textureCompression 0\n                -transparencyAlgorithm \"perPolygonSort\" \n                -transpInShadows 0\n                -cullingOverride \"none\" \n                -lowQualityLighting 0\n                -maximumNumHardwareLights 1\n                -occlusionCulling 0\n                -shadingModel 0\n                -useBaseRenderer 0\n                -useReducedRenderer 0\n                -smallObjectCulling 0\n                -smallObjectThreshold -1 \n                -interactiveDisableShadows 0\n"
		+ "                -interactiveBackFaceCull 0\n                -sortTransparent 1\n                -nurbsCurves 1\n                -nurbsSurfaces 1\n                -polymeshes 1\n                -subdivSurfaces 1\n                -planes 1\n                -lights 1\n                -cameras 1\n                -controlVertices 1\n                -hulls 1\n                -grid 1\n                -imagePlane 1\n                -joints 1\n                -ikHandles 1\n                -deformers 1\n                -dynamics 1\n                -fluids 1\n                -hairSystems 1\n                -follicles 1\n                -nCloths 1\n                -nParticles 1\n                -nRigids 1\n                -dynamicConstraints 1\n                -locators 1\n                -manipulators 1\n                -pluginShapes 1\n                -dimensions 1\n                -handles 1\n                -pivots 1\n                -textures 1\n                -strokes 1\n                -motionTrails 1\n                -clipGhosts 1\n                -greasePencils 1\n"
		+ "                -shadows 0\n                $editorName;\n            modelEditor -e -viewSelected 0 $editorName;\n            modelEditor -e \n                -pluginObjects \"gpuCacheDisplayFilter\" 1 \n                $editorName;\n\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n\t\tmodelPanel -edit -l (localizedPanelLabel(\"Front View\")) -mbv $menusOkayInPanels  $panelName;\n\t\t$editorName = $panelName;\n        modelEditor -e \n            -camera \"front\" \n            -useInteractiveMode 0\n            -displayLights \"default\" \n            -displayAppearance \"wireframe\" \n            -activeOnly 0\n            -ignorePanZoom 0\n            -wireframeOnShaded 0\n            -headsUpDisplay 1\n            -selectionHiliteDisplay 1\n            -useDefaultMaterial 0\n            -bufferMode \"double\" \n            -twoSidedLighting 1\n            -backfaceCulling 1\n            -xray 0\n            -jointXray 0\n            -activeComponentsXray 0\n            -displayTextures 0\n            -smoothWireframe 0\n            -lineWidth 1\n"
		+ "            -textureAnisotropic 0\n            -textureHilight 1\n            -textureSampling 2\n            -textureDisplay \"modulate\" \n            -textureMaxSize 16384\n            -fogging 0\n            -fogSource \"fragment\" \n            -fogMode \"linear\" \n            -fogStart 0\n            -fogEnd 100\n            -fogDensity 0.1\n            -fogColor 0.5 0.5 0.5 1 \n            -maxConstantTransparency 1\n            -rendererName \"base_OpenGL_Renderer\" \n            -objectFilterShowInHUD 1\n            -isFiltered 0\n            -colorResolution 256 256 \n            -bumpResolution 512 512 \n            -textureCompression 0\n            -transparencyAlgorithm \"perPolygonSort\" \n            -transpInShadows 0\n            -cullingOverride \"none\" \n            -lowQualityLighting 0\n            -maximumNumHardwareLights 1\n            -occlusionCulling 0\n            -shadingModel 0\n            -useBaseRenderer 0\n            -useReducedRenderer 0\n            -smallObjectCulling 0\n            -smallObjectThreshold -1 \n            -interactiveDisableShadows 0\n"
		+ "            -interactiveBackFaceCull 0\n            -sortTransparent 1\n            -nurbsCurves 1\n            -nurbsSurfaces 1\n            -polymeshes 1\n            -subdivSurfaces 1\n            -planes 1\n            -lights 1\n            -cameras 1\n            -controlVertices 1\n            -hulls 1\n            -grid 1\n            -imagePlane 1\n            -joints 1\n            -ikHandles 1\n            -deformers 1\n            -dynamics 1\n            -fluids 1\n            -hairSystems 1\n            -follicles 1\n            -nCloths 1\n            -nParticles 1\n            -nRigids 1\n            -dynamicConstraints 1\n            -locators 1\n            -manipulators 1\n            -pluginShapes 1\n            -dimensions 1\n            -handles 1\n            -pivots 1\n            -textures 1\n            -strokes 1\n            -motionTrails 1\n            -clipGhosts 1\n            -greasePencils 1\n            -shadows 0\n            $editorName;\n        modelEditor -e -viewSelected 0 $editorName;\n        modelEditor -e \n"
		+ "            -pluginObjects \"gpuCacheDisplayFilter\" 1 \n            $editorName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextPanel \"modelPanel\" (localizedPanelLabel(\"Persp View\")) `;\n\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `modelPanel -unParent -l (localizedPanelLabel(\"Persp View\")) -mbv $menusOkayInPanels `;\n\t\t\t$editorName = $panelName;\n            modelEditor -e \n                -camera \"persp\" \n                -useInteractiveMode 0\n                -displayLights \"default\" \n                -displayAppearance \"smoothShaded\" \n                -activeOnly 0\n                -ignorePanZoom 0\n                -wireframeOnShaded 0\n                -headsUpDisplay 1\n                -selectionHiliteDisplay 1\n                -useDefaultMaterial 0\n                -bufferMode \"double\" \n                -twoSidedLighting 1\n                -backfaceCulling 1\n                -xray 0\n                -jointXray 0\n                -activeComponentsXray 0\n"
		+ "                -displayTextures 0\n                -smoothWireframe 0\n                -lineWidth 1\n                -textureAnisotropic 0\n                -textureHilight 1\n                -textureSampling 2\n                -textureDisplay \"modulate\" \n                -textureMaxSize 16384\n                -fogging 0\n                -fogSource \"fragment\" \n                -fogMode \"linear\" \n                -fogStart 0\n                -fogEnd 100\n                -fogDensity 0.1\n                -fogColor 0.5 0.5 0.5 1 \n                -maxConstantTransparency 1\n                -rendererName \"base_OpenGL_Renderer\" \n                -objectFilterShowInHUD 1\n                -isFiltered 0\n                -colorResolution 256 256 \n                -bumpResolution 512 512 \n                -textureCompression 0\n                -transparencyAlgorithm \"perPolygonSort\" \n                -transpInShadows 0\n                -cullingOverride \"none\" \n                -lowQualityLighting 0\n                -maximumNumHardwareLights 1\n                -occlusionCulling 0\n"
		+ "                -shadingModel 0\n                -useBaseRenderer 0\n                -useReducedRenderer 0\n                -smallObjectCulling 0\n                -smallObjectThreshold -1 \n                -interactiveDisableShadows 0\n                -interactiveBackFaceCull 0\n                -sortTransparent 1\n                -nurbsCurves 1\n                -nurbsSurfaces 1\n                -polymeshes 1\n                -subdivSurfaces 1\n                -planes 1\n                -lights 1\n                -cameras 1\n                -controlVertices 1\n                -hulls 1\n                -grid 1\n                -imagePlane 1\n                -joints 1\n                -ikHandles 1\n                -deformers 1\n                -dynamics 1\n                -fluids 1\n                -hairSystems 1\n                -follicles 1\n                -nCloths 1\n                -nParticles 1\n                -nRigids 1\n                -dynamicConstraints 1\n                -locators 1\n                -manipulators 1\n                -pluginShapes 1\n"
		+ "                -dimensions 1\n                -handles 1\n                -pivots 1\n                -textures 1\n                -strokes 1\n                -motionTrails 1\n                -clipGhosts 1\n                -greasePencils 1\n                -shadows 0\n                $editorName;\n            modelEditor -e -viewSelected 0 $editorName;\n            modelEditor -e \n                -pluginObjects \"gpuCacheDisplayFilter\" 1 \n                $editorName;\n\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n\t\tmodelPanel -edit -l (localizedPanelLabel(\"Persp View\")) -mbv $menusOkayInPanels  $panelName;\n\t\t$editorName = $panelName;\n        modelEditor -e \n            -camera \"persp\" \n            -useInteractiveMode 0\n            -displayLights \"default\" \n            -displayAppearance \"smoothShaded\" \n            -activeOnly 0\n            -ignorePanZoom 0\n            -wireframeOnShaded 0\n            -headsUpDisplay 1\n            -selectionHiliteDisplay 1\n            -useDefaultMaterial 0\n            -bufferMode \"double\" \n"
		+ "            -twoSidedLighting 1\n            -backfaceCulling 1\n            -xray 0\n            -jointXray 0\n            -activeComponentsXray 0\n            -displayTextures 0\n            -smoothWireframe 0\n            -lineWidth 1\n            -textureAnisotropic 0\n            -textureHilight 1\n            -textureSampling 2\n            -textureDisplay \"modulate\" \n            -textureMaxSize 16384\n            -fogging 0\n            -fogSource \"fragment\" \n            -fogMode \"linear\" \n            -fogStart 0\n            -fogEnd 100\n            -fogDensity 0.1\n            -fogColor 0.5 0.5 0.5 1 \n            -maxConstantTransparency 1\n            -rendererName \"base_OpenGL_Renderer\" \n            -objectFilterShowInHUD 1\n            -isFiltered 0\n            -colorResolution 256 256 \n            -bumpResolution 512 512 \n            -textureCompression 0\n            -transparencyAlgorithm \"perPolygonSort\" \n            -transpInShadows 0\n            -cullingOverride \"none\" \n            -lowQualityLighting 0\n            -maximumNumHardwareLights 1\n"
		+ "            -occlusionCulling 0\n            -shadingModel 0\n            -useBaseRenderer 0\n            -useReducedRenderer 0\n            -smallObjectCulling 0\n            -smallObjectThreshold -1 \n            -interactiveDisableShadows 0\n            -interactiveBackFaceCull 0\n            -sortTransparent 1\n            -nurbsCurves 1\n            -nurbsSurfaces 1\n            -polymeshes 1\n            -subdivSurfaces 1\n            -planes 1\n            -lights 1\n            -cameras 1\n            -controlVertices 1\n            -hulls 1\n            -grid 1\n            -imagePlane 1\n            -joints 1\n            -ikHandles 1\n            -deformers 1\n            -dynamics 1\n            -fluids 1\n            -hairSystems 1\n            -follicles 1\n            -nCloths 1\n            -nParticles 1\n            -nRigids 1\n            -dynamicConstraints 1\n            -locators 1\n            -manipulators 1\n            -pluginShapes 1\n            -dimensions 1\n            -handles 1\n            -pivots 1\n            -textures 1\n"
		+ "            -strokes 1\n            -motionTrails 1\n            -clipGhosts 1\n            -greasePencils 1\n            -shadows 0\n            $editorName;\n        modelEditor -e -viewSelected 0 $editorName;\n        modelEditor -e \n            -pluginObjects \"gpuCacheDisplayFilter\" 1 \n            $editorName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextPanel \"outlinerPanel\" (localizedPanelLabel(\"Outliner\")) `;\n\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `outlinerPanel -unParent -l (localizedPanelLabel(\"Outliner\")) -mbv $menusOkayInPanels `;\n\t\t\t$editorName = $panelName;\n            outlinerEditor -e \n                -docTag \"isolOutln_fromSeln\" \n                -showShapes 0\n                -showReferenceNodes 0\n                -showReferenceMembers 0\n                -showAttributes 0\n                -showConnected 0\n                -showAnimCurvesOnly 0\n                -showMuteInfo 0\n                -organizeByLayer 1\n                -showAnimLayerWeight 1\n"
		+ "                -autoExpandLayers 1\n                -autoExpand 0\n                -showDagOnly 1\n                -showAssets 1\n                -showContainedOnly 1\n                -showPublishedAsConnected 0\n                -showContainerContents 1\n                -ignoreDagHierarchy 0\n                -expandConnections 0\n                -showUpstreamCurves 1\n                -showUnitlessCurves 1\n                -showCompounds 1\n                -showLeafs 1\n                -showNumericAttrsOnly 0\n                -highlightActive 1\n                -autoSelectNewObjects 0\n                -doNotSelectNewObjects 0\n                -dropIsParent 1\n                -transmitFilters 0\n                -setFilter \"defaultSetFilter\" \n                -showSetMembers 1\n                -allowMultiSelection 1\n                -alwaysToggleSelect 0\n                -directSelect 0\n                -displayMode \"DAG\" \n                -expandObjects 0\n                -setsIgnoreFilters 1\n                -containersIgnoreFilters 0\n                -editAttrName 0\n"
		+ "                -showAttrValues 0\n                -highlightSecondary 0\n                -showUVAttrsOnly 0\n                -showTextureNodesOnly 0\n                -attrAlphaOrder \"default\" \n                -animLayerFilterOptions \"allAffecting\" \n                -sortOrder \"none\" \n                -longNames 0\n                -niceNames 1\n                -showNamespace 1\n                -showPinIcons 0\n                -mapMotionTrails 0\n                $editorName;\n\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n\t\toutlinerPanel -edit -l (localizedPanelLabel(\"Outliner\")) -mbv $menusOkayInPanels  $panelName;\n\t\t$editorName = $panelName;\n        outlinerEditor -e \n            -docTag \"isolOutln_fromSeln\" \n            -showShapes 0\n            -showReferenceNodes 0\n            -showReferenceMembers 0\n            -showAttributes 0\n            -showConnected 0\n            -showAnimCurvesOnly 0\n            -showMuteInfo 0\n            -organizeByLayer 1\n            -showAnimLayerWeight 1\n            -autoExpandLayers 1\n"
		+ "            -autoExpand 0\n            -showDagOnly 1\n            -showAssets 1\n            -showContainedOnly 1\n            -showPublishedAsConnected 0\n            -showContainerContents 1\n            -ignoreDagHierarchy 0\n            -expandConnections 0\n            -showUpstreamCurves 1\n            -showUnitlessCurves 1\n            -showCompounds 1\n            -showLeafs 1\n            -showNumericAttrsOnly 0\n            -highlightActive 1\n            -autoSelectNewObjects 0\n            -doNotSelectNewObjects 0\n            -dropIsParent 1\n            -transmitFilters 0\n            -setFilter \"defaultSetFilter\" \n            -showSetMembers 1\n            -allowMultiSelection 1\n            -alwaysToggleSelect 0\n            -directSelect 0\n            -displayMode \"DAG\" \n            -expandObjects 0\n            -setsIgnoreFilters 1\n            -containersIgnoreFilters 0\n            -editAttrName 0\n            -showAttrValues 0\n            -highlightSecondary 0\n            -showUVAttrsOnly 0\n            -showTextureNodesOnly 0\n"
		+ "            -attrAlphaOrder \"default\" \n            -animLayerFilterOptions \"allAffecting\" \n            -sortOrder \"none\" \n            -longNames 0\n            -niceNames 1\n            -showNamespace 1\n            -showPinIcons 0\n            -mapMotionTrails 0\n            $editorName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextScriptedPanel \"graphEditor\" (localizedPanelLabel(\"Graph Editor\")) `;\n\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `scriptedPanel -unParent  -type \"graphEditor\" -l (localizedPanelLabel(\"Graph Editor\")) -mbv $menusOkayInPanels `;\n\n\t\t\t$editorName = ($panelName+\"OutlineEd\");\n            outlinerEditor -e \n                -showShapes 1\n                -showReferenceNodes 0\n                -showReferenceMembers 0\n                -showAttributes 1\n                -showConnected 1\n                -showAnimCurvesOnly 1\n                -showMuteInfo 0\n                -organizeByLayer 1\n                -showAnimLayerWeight 1\n"
		+ "                -autoExpandLayers 1\n                -autoExpand 1\n                -showDagOnly 0\n                -showAssets 1\n                -showContainedOnly 0\n                -showPublishedAsConnected 0\n                -showContainerContents 0\n                -ignoreDagHierarchy 0\n                -expandConnections 1\n                -showUpstreamCurves 1\n                -showUnitlessCurves 1\n                -showCompounds 0\n                -showLeafs 1\n                -showNumericAttrsOnly 1\n                -highlightActive 0\n                -autoSelectNewObjects 1\n                -doNotSelectNewObjects 0\n                -dropIsParent 1\n                -transmitFilters 1\n                -setFilter \"0\" \n                -showSetMembers 0\n                -allowMultiSelection 1\n                -alwaysToggleSelect 0\n                -directSelect 0\n                -displayMode \"DAG\" \n                -expandObjects 0\n                -setsIgnoreFilters 1\n                -containersIgnoreFilters 0\n                -editAttrName 0\n"
		+ "                -showAttrValues 0\n                -highlightSecondary 0\n                -showUVAttrsOnly 0\n                -showTextureNodesOnly 0\n                -attrAlphaOrder \"default\" \n                -animLayerFilterOptions \"allAffecting\" \n                -sortOrder \"none\" \n                -longNames 0\n                -niceNames 1\n                -showNamespace 1\n                -showPinIcons 1\n                -mapMotionTrails 1\n                $editorName;\n\n\t\t\t$editorName = ($panelName+\"GraphEd\");\n            animCurveEditor -e \n                -displayKeys 1\n                -displayTangents 0\n                -displayActiveKeys 0\n                -displayActiveKeyTangents 1\n                -displayInfinities 0\n                -autoFit 0\n                -snapTime \"integer\" \n                -snapValue \"none\" \n                -showResults \"off\" \n                -showBufferCurves \"off\" \n                -smoothness \"fine\" \n                -resultSamples 1\n                -resultScreenSamples 0\n                -resultUpdate \"delayed\" \n"
		+ "                -showUpstreamCurves 1\n                -stackedCurves 0\n                -stackedCurvesMin -1\n                -stackedCurvesMax 1\n                -stackedCurvesSpace 0.2\n                -displayNormalized 0\n                -preSelectionHighlight 0\n                -constrainDrag 0\n                -classicMode 1\n                $editorName;\n\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n\t\tscriptedPanel -edit -l (localizedPanelLabel(\"Graph Editor\")) -mbv $menusOkayInPanels  $panelName;\n\n\t\t\t$editorName = ($panelName+\"OutlineEd\");\n            outlinerEditor -e \n                -showShapes 1\n                -showReferenceNodes 0\n                -showReferenceMembers 0\n                -showAttributes 1\n                -showConnected 1\n                -showAnimCurvesOnly 1\n                -showMuteInfo 0\n                -organizeByLayer 1\n                -showAnimLayerWeight 1\n                -autoExpandLayers 1\n                -autoExpand 1\n                -showDagOnly 0\n                -showAssets 1\n"
		+ "                -showContainedOnly 0\n                -showPublishedAsConnected 0\n                -showContainerContents 0\n                -ignoreDagHierarchy 0\n                -expandConnections 1\n                -showUpstreamCurves 1\n                -showUnitlessCurves 1\n                -showCompounds 0\n                -showLeafs 1\n                -showNumericAttrsOnly 1\n                -highlightActive 0\n                -autoSelectNewObjects 1\n                -doNotSelectNewObjects 0\n                -dropIsParent 1\n                -transmitFilters 1\n                -setFilter \"0\" \n                -showSetMembers 0\n                -allowMultiSelection 1\n                -alwaysToggleSelect 0\n                -directSelect 0\n                -displayMode \"DAG\" \n                -expandObjects 0\n                -setsIgnoreFilters 1\n                -containersIgnoreFilters 0\n                -editAttrName 0\n                -showAttrValues 0\n                -highlightSecondary 0\n                -showUVAttrsOnly 0\n                -showTextureNodesOnly 0\n"
		+ "                -attrAlphaOrder \"default\" \n                -animLayerFilterOptions \"allAffecting\" \n                -sortOrder \"none\" \n                -longNames 0\n                -niceNames 1\n                -showNamespace 1\n                -showPinIcons 1\n                -mapMotionTrails 1\n                $editorName;\n\n\t\t\t$editorName = ($panelName+\"GraphEd\");\n            animCurveEditor -e \n                -displayKeys 1\n                -displayTangents 0\n                -displayActiveKeys 0\n                -displayActiveKeyTangents 1\n                -displayInfinities 0\n                -autoFit 0\n                -snapTime \"integer\" \n                -snapValue \"none\" \n                -showResults \"off\" \n                -showBufferCurves \"off\" \n                -smoothness \"fine\" \n                -resultSamples 1\n                -resultScreenSamples 0\n                -resultUpdate \"delayed\" \n                -showUpstreamCurves 1\n                -stackedCurves 0\n                -stackedCurvesMin -1\n                -stackedCurvesMax 1\n"
		+ "                -stackedCurvesSpace 0.2\n                -displayNormalized 0\n                -preSelectionHighlight 0\n                -constrainDrag 0\n                -classicMode 1\n                $editorName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextScriptedPanel \"dopeSheetPanel\" (localizedPanelLabel(\"Dope Sheet\")) `;\n\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `scriptedPanel -unParent  -type \"dopeSheetPanel\" -l (localizedPanelLabel(\"Dope Sheet\")) -mbv $menusOkayInPanels `;\n\n\t\t\t$editorName = ($panelName+\"OutlineEd\");\n            outlinerEditor -e \n                -showShapes 1\n                -showReferenceNodes 0\n                -showReferenceMembers 0\n                -showAttributes 1\n                -showConnected 1\n                -showAnimCurvesOnly 1\n                -showMuteInfo 0\n                -organizeByLayer 1\n                -showAnimLayerWeight 1\n                -autoExpandLayers 1\n                -autoExpand 0\n"
		+ "                -showDagOnly 0\n                -showAssets 1\n                -showContainedOnly 0\n                -showPublishedAsConnected 0\n                -showContainerContents 0\n                -ignoreDagHierarchy 0\n                -expandConnections 1\n                -showUpstreamCurves 1\n                -showUnitlessCurves 0\n                -showCompounds 1\n                -showLeafs 1\n                -showNumericAttrsOnly 1\n                -highlightActive 0\n                -autoSelectNewObjects 0\n                -doNotSelectNewObjects 1\n                -dropIsParent 1\n                -transmitFilters 0\n                -setFilter \"0\" \n                -showSetMembers 0\n                -allowMultiSelection 1\n                -alwaysToggleSelect 0\n                -directSelect 0\n                -displayMode \"DAG\" \n                -expandObjects 0\n                -setsIgnoreFilters 1\n                -containersIgnoreFilters 0\n                -editAttrName 0\n                -showAttrValues 0\n                -highlightSecondary 0\n"
		+ "                -showUVAttrsOnly 0\n                -showTextureNodesOnly 0\n                -attrAlphaOrder \"default\" \n                -animLayerFilterOptions \"allAffecting\" \n                -sortOrder \"none\" \n                -longNames 0\n                -niceNames 1\n                -showNamespace 1\n                -showPinIcons 0\n                -mapMotionTrails 1\n                $editorName;\n\n\t\t\t$editorName = ($panelName+\"DopeSheetEd\");\n            dopeSheetEditor -e \n                -displayKeys 1\n                -displayTangents 0\n                -displayActiveKeys 0\n                -displayActiveKeyTangents 0\n                -displayInfinities 0\n                -autoFit 0\n                -snapTime \"integer\" \n                -snapValue \"none\" \n                -outliner \"dopeSheetPanel1OutlineEd\" \n                -showSummary 1\n                -showScene 0\n                -hierarchyBelow 0\n                -showTicks 1\n                -selectionWindow 0 0 0 0 \n                $editorName;\n\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n"
		+ "\t\tscriptedPanel -edit -l (localizedPanelLabel(\"Dope Sheet\")) -mbv $menusOkayInPanels  $panelName;\n\n\t\t\t$editorName = ($panelName+\"OutlineEd\");\n            outlinerEditor -e \n                -showShapes 1\n                -showReferenceNodes 0\n                -showReferenceMembers 0\n                -showAttributes 1\n                -showConnected 1\n                -showAnimCurvesOnly 1\n                -showMuteInfo 0\n                -organizeByLayer 1\n                -showAnimLayerWeight 1\n                -autoExpandLayers 1\n                -autoExpand 0\n                -showDagOnly 0\n                -showAssets 1\n                -showContainedOnly 0\n                -showPublishedAsConnected 0\n                -showContainerContents 0\n                -ignoreDagHierarchy 0\n                -expandConnections 1\n                -showUpstreamCurves 1\n                -showUnitlessCurves 0\n                -showCompounds 1\n                -showLeafs 1\n                -showNumericAttrsOnly 1\n                -highlightActive 0\n"
		+ "                -autoSelectNewObjects 0\n                -doNotSelectNewObjects 1\n                -dropIsParent 1\n                -transmitFilters 0\n                -setFilter \"0\" \n                -showSetMembers 0\n                -allowMultiSelection 1\n                -alwaysToggleSelect 0\n                -directSelect 0\n                -displayMode \"DAG\" \n                -expandObjects 0\n                -setsIgnoreFilters 1\n                -containersIgnoreFilters 0\n                -editAttrName 0\n                -showAttrValues 0\n                -highlightSecondary 0\n                -showUVAttrsOnly 0\n                -showTextureNodesOnly 0\n                -attrAlphaOrder \"default\" \n                -animLayerFilterOptions \"allAffecting\" \n                -sortOrder \"none\" \n                -longNames 0\n                -niceNames 1\n                -showNamespace 1\n                -showPinIcons 0\n                -mapMotionTrails 1\n                $editorName;\n\n\t\t\t$editorName = ($panelName+\"DopeSheetEd\");\n            dopeSheetEditor -e \n"
		+ "                -displayKeys 1\n                -displayTangents 0\n                -displayActiveKeys 0\n                -displayActiveKeyTangents 0\n                -displayInfinities 0\n                -autoFit 0\n                -snapTime \"integer\" \n                -snapValue \"none\" \n                -outliner \"dopeSheetPanel1OutlineEd\" \n                -showSummary 1\n                -showScene 0\n                -hierarchyBelow 0\n                -showTicks 1\n                -selectionWindow 0 0 0 0 \n                $editorName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextScriptedPanel \"clipEditorPanel\" (localizedPanelLabel(\"Trax Editor\")) `;\n\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `scriptedPanel -unParent  -type \"clipEditorPanel\" -l (localizedPanelLabel(\"Trax Editor\")) -mbv $menusOkayInPanels `;\n\n\t\t\t$editorName = clipEditorNameFromPanel($panelName);\n            clipEditor -e \n                -displayKeys 0\n                -displayTangents 0\n"
		+ "                -displayActiveKeys 0\n                -displayActiveKeyTangents 0\n                -displayInfinities 0\n                -autoFit 0\n                -snapTime \"none\" \n                -snapValue \"none\" \n                -manageSequencer 0 \n                $editorName;\n\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n\t\tscriptedPanel -edit -l (localizedPanelLabel(\"Trax Editor\")) -mbv $menusOkayInPanels  $panelName;\n\n\t\t\t$editorName = clipEditorNameFromPanel($panelName);\n            clipEditor -e \n                -displayKeys 0\n                -displayTangents 0\n                -displayActiveKeys 0\n                -displayActiveKeyTangents 0\n                -displayInfinities 0\n                -autoFit 0\n                -snapTime \"none\" \n                -snapValue \"none\" \n                -manageSequencer 0 \n                $editorName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextScriptedPanel \"sequenceEditorPanel\" (localizedPanelLabel(\"Camera Sequencer\")) `;\n"
		+ "\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `scriptedPanel -unParent  -type \"sequenceEditorPanel\" -l (localizedPanelLabel(\"Camera Sequencer\")) -mbv $menusOkayInPanels `;\n\n\t\t\t$editorName = sequenceEditorNameFromPanel($panelName);\n            clipEditor -e \n                -displayKeys 0\n                -displayTangents 0\n                -displayActiveKeys 0\n                -displayActiveKeyTangents 0\n                -displayInfinities 0\n                -autoFit 0\n                -snapTime \"none\" \n                -snapValue \"none\" \n                -manageSequencer 1 \n                $editorName;\n\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n\t\tscriptedPanel -edit -l (localizedPanelLabel(\"Camera Sequencer\")) -mbv $menusOkayInPanels  $panelName;\n\n\t\t\t$editorName = sequenceEditorNameFromPanel($panelName);\n            clipEditor -e \n                -displayKeys 0\n                -displayTangents 0\n                -displayActiveKeys 0\n                -displayActiveKeyTangents 0\n                -displayInfinities 0\n"
		+ "                -autoFit 0\n                -snapTime \"none\" \n                -snapValue \"none\" \n                -manageSequencer 1 \n                $editorName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextScriptedPanel \"hyperGraphPanel\" (localizedPanelLabel(\"Hypergraph Hierarchy\")) `;\n\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `scriptedPanel -unParent  -type \"hyperGraphPanel\" -l (localizedPanelLabel(\"Hypergraph Hierarchy\")) -mbv $menusOkayInPanels `;\n\n\t\t\t$editorName = ($panelName+\"HyperGraphEd\");\n            hyperGraph -e \n                -graphLayoutStyle \"hierarchicalLayout\" \n                -orientation \"horiz\" \n                -mergeConnections 0\n                -zoom 1\n                -animateTransition 0\n                -showRelationships 1\n                -showShapes 0\n                -showDeformers 0\n                -showExpressions 0\n                -showConstraints 0\n                -showConnectionFromSelected 0\n"
		+ "                -showConnectionToSelected 0\n                -showUnderworld 0\n                -showInvisible 0\n                -transitionFrames 1\n                -opaqueContainers 0\n                -freeform 0\n                -imagePosition 0 0 \n                -imageScale 1\n                -imageEnabled 0\n                -graphType \"DAG\" \n                -heatMapDisplay 0\n                -updateSelection 1\n                -updateNodeAdded 1\n                -useDrawOverrideColor 0\n                -limitGraphTraversal -1\n                -range 0 0 \n                -iconSize \"smallIcons\" \n                -showCachedConnections 0\n                $editorName;\n\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n\t\tscriptedPanel -edit -l (localizedPanelLabel(\"Hypergraph Hierarchy\")) -mbv $menusOkayInPanels  $panelName;\n\n\t\t\t$editorName = ($panelName+\"HyperGraphEd\");\n            hyperGraph -e \n                -graphLayoutStyle \"hierarchicalLayout\" \n                -orientation \"horiz\" \n                -mergeConnections 0\n"
		+ "                -zoom 1\n                -animateTransition 0\n                -showRelationships 1\n                -showShapes 0\n                -showDeformers 0\n                -showExpressions 0\n                -showConstraints 0\n                -showConnectionFromSelected 0\n                -showConnectionToSelected 0\n                -showUnderworld 0\n                -showInvisible 0\n                -transitionFrames 1\n                -opaqueContainers 0\n                -freeform 0\n                -imagePosition 0 0 \n                -imageScale 1\n                -imageEnabled 0\n                -graphType \"DAG\" \n                -heatMapDisplay 0\n                -updateSelection 1\n                -updateNodeAdded 1\n                -useDrawOverrideColor 0\n                -limitGraphTraversal -1\n                -range 0 0 \n                -iconSize \"smallIcons\" \n                -showCachedConnections 0\n                $editorName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextScriptedPanel \"hyperShadePanel\" (localizedPanelLabel(\"Hypershade\")) `;\n"
		+ "\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `scriptedPanel -unParent  -type \"hyperShadePanel\" -l (localizedPanelLabel(\"Hypershade\")) -mbv $menusOkayInPanels `;\n\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n\t\tscriptedPanel -edit -l (localizedPanelLabel(\"Hypershade\")) -mbv $menusOkayInPanels  $panelName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextScriptedPanel \"visorPanel\" (localizedPanelLabel(\"Visor\")) `;\n\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `scriptedPanel -unParent  -type \"visorPanel\" -l (localizedPanelLabel(\"Visor\")) -mbv $menusOkayInPanels `;\n\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n\t\tscriptedPanel -edit -l (localizedPanelLabel(\"Visor\")) -mbv $menusOkayInPanels  $panelName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextScriptedPanel \"nodeEditorPanel\" (localizedPanelLabel(\"Node Editor\")) `;\n\tif (\"\" == $panelName) {\n"
		+ "\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `scriptedPanel -unParent  -type \"nodeEditorPanel\" -l (localizedPanelLabel(\"Node Editor\")) -mbv $menusOkayInPanels `;\n\n\t\t\t$editorName = ($panelName+\"NodeEditorEd\");\n            nodeEditor -e \n                -allAttributes 0\n                -allNodes 0\n                -autoSizeNodes 1\n                -createNodeCommand \"nodeEdCreateNodeCommand\" \n                -defaultPinnedState 0\n                -ignoreAssets 1\n                -additiveGraphingMode 0\n                -settingsChangedCallback \"nodeEdSyncControls\" \n                -traversalDepthLimit -1\n                -keyPressCommand \"nodeEdKeyPressCommand\" \n                -keyReleaseCommand \"nodeEdKeyReleaseCommand\" \n                -nodeTitleMode \"name\" \n                -gridSnap 0\n                -gridVisibility 1\n                -popupMenuScript \"nodeEdBuildPanelMenus\" \n                -island 0\n                -showNamespace 1\n                -showShapes 1\n                -showSGShapes 0\n                -showTransforms 1\n"
		+ "                -syncedSelection 1\n                -extendToShapes 1\n                $editorName;;\n\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n\t\tscriptedPanel -edit -l (localizedPanelLabel(\"Node Editor\")) -mbv $menusOkayInPanels  $panelName;\n\n\t\t\t$editorName = ($panelName+\"NodeEditorEd\");\n            nodeEditor -e \n                -allAttributes 0\n                -allNodes 0\n                -autoSizeNodes 1\n                -createNodeCommand \"nodeEdCreateNodeCommand\" \n                -defaultPinnedState 0\n                -ignoreAssets 1\n                -additiveGraphingMode 0\n                -settingsChangedCallback \"nodeEdSyncControls\" \n                -traversalDepthLimit -1\n                -keyPressCommand \"nodeEdKeyPressCommand\" \n                -keyReleaseCommand \"nodeEdKeyReleaseCommand\" \n                -nodeTitleMode \"name\" \n                -gridSnap 0\n                -gridVisibility 1\n                -popupMenuScript \"nodeEdBuildPanelMenus\" \n                -island 0\n                -showNamespace 1\n"
		+ "                -showShapes 1\n                -showSGShapes 0\n                -showTransforms 1\n                -syncedSelection 1\n                -extendToShapes 1\n                $editorName;;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextScriptedPanel \"createNodePanel\" (localizedPanelLabel(\"Create Node\")) `;\n\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `scriptedPanel -unParent  -type \"createNodePanel\" -l (localizedPanelLabel(\"Create Node\")) -mbv $menusOkayInPanels `;\n\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n\t\tscriptedPanel -edit -l (localizedPanelLabel(\"Create Node\")) -mbv $menusOkayInPanels  $panelName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextScriptedPanel \"polyTexturePlacementPanel\" (localizedPanelLabel(\"UV Texture Editor\")) `;\n\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `scriptedPanel -unParent  -type \"polyTexturePlacementPanel\" -l (localizedPanelLabel(\"UV Texture Editor\")) -mbv $menusOkayInPanels `;\n"
		+ "\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n\t\tscriptedPanel -edit -l (localizedPanelLabel(\"UV Texture Editor\")) -mbv $menusOkayInPanels  $panelName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextScriptedPanel \"renderWindowPanel\" (localizedPanelLabel(\"Render View\")) `;\n\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `scriptedPanel -unParent  -type \"renderWindowPanel\" -l (localizedPanelLabel(\"Render View\")) -mbv $menusOkayInPanels `;\n\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n\t\tscriptedPanel -edit -l (localizedPanelLabel(\"Render View\")) -mbv $menusOkayInPanels  $panelName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextPanel \"blendShapePanel\" (localizedPanelLabel(\"Blend Shape\")) `;\n\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\tblendShapePanel -unParent -l (localizedPanelLabel(\"Blend Shape\")) -mbv $menusOkayInPanels ;\n\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n"
		+ "\t\tblendShapePanel -edit -l (localizedPanelLabel(\"Blend Shape\")) -mbv $menusOkayInPanels  $panelName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextScriptedPanel \"dynRelEdPanel\" (localizedPanelLabel(\"Dynamic Relationships\")) `;\n\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `scriptedPanel -unParent  -type \"dynRelEdPanel\" -l (localizedPanelLabel(\"Dynamic Relationships\")) -mbv $menusOkayInPanels `;\n\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n\t\tscriptedPanel -edit -l (localizedPanelLabel(\"Dynamic Relationships\")) -mbv $menusOkayInPanels  $panelName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextScriptedPanel \"relationshipPanel\" (localizedPanelLabel(\"Relationship Editor\")) `;\n\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `scriptedPanel -unParent  -type \"relationshipPanel\" -l (localizedPanelLabel(\"Relationship Editor\")) -mbv $menusOkayInPanels `;\n"
		+ "\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n\t\tscriptedPanel -edit -l (localizedPanelLabel(\"Relationship Editor\")) -mbv $menusOkayInPanels  $panelName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextScriptedPanel \"referenceEditorPanel\" (localizedPanelLabel(\"Reference Editor\")) `;\n\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `scriptedPanel -unParent  -type \"referenceEditorPanel\" -l (localizedPanelLabel(\"Reference Editor\")) -mbv $menusOkayInPanels `;\n\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n\t\tscriptedPanel -edit -l (localizedPanelLabel(\"Reference Editor\")) -mbv $menusOkayInPanels  $panelName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextScriptedPanel \"componentEditorPanel\" (localizedPanelLabel(\"Component Editor\")) `;\n\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `scriptedPanel -unParent  -type \"componentEditorPanel\" -l (localizedPanelLabel(\"Component Editor\")) -mbv $menusOkayInPanels `;\n"
		+ "\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n\t\tscriptedPanel -edit -l (localizedPanelLabel(\"Component Editor\")) -mbv $menusOkayInPanels  $panelName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextScriptedPanel \"dynPaintScriptedPanelType\" (localizedPanelLabel(\"Paint Effects\")) `;\n\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `scriptedPanel -unParent  -type \"dynPaintScriptedPanelType\" -l (localizedPanelLabel(\"Paint Effects\")) -mbv $menusOkayInPanels `;\n\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n\t\tscriptedPanel -edit -l (localizedPanelLabel(\"Paint Effects\")) -mbv $menusOkayInPanels  $panelName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\t$panelName = `sceneUIReplacement -getNextScriptedPanel \"scriptEditorPanel\" (localizedPanelLabel(\"Script Editor\")) `;\n\tif (\"\" == $panelName) {\n\t\tif ($useSceneConfig) {\n\t\t\t$panelName = `scriptedPanel -unParent  -type \"scriptEditorPanel\" -l (localizedPanelLabel(\"Script Editor\")) -mbv $menusOkayInPanels `;\n"
		+ "\t\t}\n\t} else {\n\t\t$label = `panel -q -label $panelName`;\n\t\tscriptedPanel -edit -l (localizedPanelLabel(\"Script Editor\")) -mbv $menusOkayInPanels  $panelName;\n\t\tif (!$useSceneConfig) {\n\t\t\tpanel -e -l $label $panelName;\n\t\t}\n\t}\n\n\n\tif ($useSceneConfig) {\n        string $configName = `getPanel -cwl (localizedPanelLabel(\"Current Layout\"))`;\n        if (\"\" != $configName) {\n\t\t\tpanelConfiguration -edit -label (localizedPanelLabel(\"Current Layout\")) \n\t\t\t\t-defaultImage \"vacantCell.xpm\"\n\t\t\t\t-image \"\"\n\t\t\t\t-sc false\n\t\t\t\t-configString \"global string $gMainPane; paneLayout -e -cn \\\"single\\\" -ps 1 100 100 $gMainPane;\"\n\t\t\t\t-removeAllPanels\n\t\t\t\t-ap false\n\t\t\t\t\t(localizedPanelLabel(\"Persp View\")) \n\t\t\t\t\t\"modelPanel\"\n"
		+ "\t\t\t\t\t\"$panelName = `modelPanel -unParent -l (localizedPanelLabel(\\\"Persp View\\\")) -mbv $menusOkayInPanels `;\\n$editorName = $panelName;\\nmodelEditor -e \\n    -cam `findStartUpCamera persp` \\n    -useInteractiveMode 0\\n    -displayLights \\\"default\\\" \\n    -displayAppearance \\\"smoothShaded\\\" \\n    -activeOnly 0\\n    -ignorePanZoom 0\\n    -wireframeOnShaded 0\\n    -headsUpDisplay 1\\n    -selectionHiliteDisplay 1\\n    -useDefaultMaterial 0\\n    -bufferMode \\\"double\\\" \\n    -twoSidedLighting 1\\n    -backfaceCulling 1\\n    -xray 0\\n    -jointXray 0\\n    -activeComponentsXray 0\\n    -displayTextures 0\\n    -smoothWireframe 0\\n    -lineWidth 1\\n    -textureAnisotropic 0\\n    -textureHilight 1\\n    -textureSampling 2\\n    -textureDisplay \\\"modulate\\\" \\n    -textureMaxSize 16384\\n    -fogging 0\\n    -fogSource \\\"fragment\\\" \\n    -fogMode \\\"linear\\\" \\n    -fogStart 0\\n    -fogEnd 100\\n    -fogDensity 0.1\\n    -fogColor 0.5 0.5 0.5 1 \\n    -maxConstantTransparency 1\\n    -rendererName \\\"base_OpenGL_Renderer\\\" \\n    -objectFilterShowInHUD 1\\n    -isFiltered 0\\n    -colorResolution 256 256 \\n    -bumpResolution 512 512 \\n    -textureCompression 0\\n    -transparencyAlgorithm \\\"perPolygonSort\\\" \\n    -transpInShadows 0\\n    -cullingOverride \\\"none\\\" \\n    -lowQualityLighting 0\\n    -maximumNumHardwareLights 1\\n    -occlusionCulling 0\\n    -shadingModel 0\\n    -useBaseRenderer 0\\n    -useReducedRenderer 0\\n    -smallObjectCulling 0\\n    -smallObjectThreshold -1 \\n    -interactiveDisableShadows 0\\n    -interactiveBackFaceCull 0\\n    -sortTransparent 1\\n    -nurbsCurves 1\\n    -nurbsSurfaces 1\\n    -polymeshes 1\\n    -subdivSurfaces 1\\n    -planes 1\\n    -lights 1\\n    -cameras 1\\n    -controlVertices 1\\n    -hulls 1\\n    -grid 1\\n    -imagePlane 1\\n    -joints 1\\n    -ikHandles 1\\n    -deformers 1\\n    -dynamics 1\\n    -fluids 1\\n    -hairSystems 1\\n    -follicles 1\\n    -nCloths 1\\n    -nParticles 1\\n    -nRigids 1\\n    -dynamicConstraints 1\\n    -locators 1\\n    -manipulators 1\\n    -pluginShapes 1\\n    -dimensions 1\\n    -handles 1\\n    -pivots 1\\n    -textures 1\\n    -strokes 1\\n    -motionTrails 1\\n    -clipGhosts 1\\n    -greasePencils 1\\n    -shadows 0\\n    $editorName;\\nmodelEditor -e -viewSelected 0 $editorName;\\nmodelEditor -e \\n    -pluginObjects \\\"gpuCacheDisplayFilter\\\" 1 \\n    $editorName\"\n"
		+ "\t\t\t\t\t\"modelPanel -edit -l (localizedPanelLabel(\\\"Persp View\\\")) -mbv $menusOkayInPanels  $panelName;\\n$editorName = $panelName;\\nmodelEditor -e \\n    -cam `findStartUpCamera persp` \\n    -useInteractiveMode 0\\n    -displayLights \\\"default\\\" \\n    -displayAppearance \\\"smoothShaded\\\" \\n    -activeOnly 0\\n    -ignorePanZoom 0\\n    -wireframeOnShaded 0\\n    -headsUpDisplay 1\\n    -selectionHiliteDisplay 1\\n    -useDefaultMaterial 0\\n    -bufferMode \\\"double\\\" \\n    -twoSidedLighting 1\\n    -backfaceCulling 1\\n    -xray 0\\n    -jointXray 0\\n    -activeComponentsXray 0\\n    -displayTextures 0\\n    -smoothWireframe 0\\n    -lineWidth 1\\n    -textureAnisotropic 0\\n    -textureHilight 1\\n    -textureSampling 2\\n    -textureDisplay \\\"modulate\\\" \\n    -textureMaxSize 16384\\n    -fogging 0\\n    -fogSource \\\"fragment\\\" \\n    -fogMode \\\"linear\\\" \\n    -fogStart 0\\n    -fogEnd 100\\n    -fogDensity 0.1\\n    -fogColor 0.5 0.5 0.5 1 \\n    -maxConstantTransparency 1\\n    -rendererName \\\"base_OpenGL_Renderer\\\" \\n    -objectFilterShowInHUD 1\\n    -isFiltered 0\\n    -colorResolution 256 256 \\n    -bumpResolution 512 512 \\n    -textureCompression 0\\n    -transparencyAlgorithm \\\"perPolygonSort\\\" \\n    -transpInShadows 0\\n    -cullingOverride \\\"none\\\" \\n    -lowQualityLighting 0\\n    -maximumNumHardwareLights 1\\n    -occlusionCulling 0\\n    -shadingModel 0\\n    -useBaseRenderer 0\\n    -useReducedRenderer 0\\n    -smallObjectCulling 0\\n    -smallObjectThreshold -1 \\n    -interactiveDisableShadows 0\\n    -interactiveBackFaceCull 0\\n    -sortTransparent 1\\n    -nurbsCurves 1\\n    -nurbsSurfaces 1\\n    -polymeshes 1\\n    -subdivSurfaces 1\\n    -planes 1\\n    -lights 1\\n    -cameras 1\\n    -controlVertices 1\\n    -hulls 1\\n    -grid 1\\n    -imagePlane 1\\n    -joints 1\\n    -ikHandles 1\\n    -deformers 1\\n    -dynamics 1\\n    -fluids 1\\n    -hairSystems 1\\n    -follicles 1\\n    -nCloths 1\\n    -nParticles 1\\n    -nRigids 1\\n    -dynamicConstraints 1\\n    -locators 1\\n    -manipulators 1\\n    -pluginShapes 1\\n    -dimensions 1\\n    -handles 1\\n    -pivots 1\\n    -textures 1\\n    -strokes 1\\n    -motionTrails 1\\n    -clipGhosts 1\\n    -greasePencils 1\\n    -shadows 0\\n    $editorName;\\nmodelEditor -e -viewSelected 0 $editorName;\\nmodelEditor -e \\n    -pluginObjects \\\"gpuCacheDisplayFilter\\\" 1 \\n    $editorName\"\n"
		+ "\t\t\t\t$configName;\n\n            setNamedPanelLayout (localizedPanelLabel(\"Current Layout\"));\n        }\n\n        panelHistory -e -clear mainPanelHistory;\n        setFocus `paneLayout -q -p1 $gMainPane`;\n        sceneUIReplacement -deleteRemaining;\n        sceneUIReplacement -clear;\n\t}\n\n\ngrid -spacing 3 -size 12 -divisions 3 -displayAxes yes -displayGridLines yes -displayDivisionLines yes -displayPerspectiveLabels no -displayOrthographicLabels no -displayAxesBold yes -perspectiveLabelPosition axis -orthographicLabelPosition edge;\nviewManip -drawCompass 0 -compassAngle 0 -frontParameters \"\" -homeParameters \"\" -selectionLockParameters \"\";\n}\n");
	setAttr ".st" 3;
createNode script -n "sceneConfigurationScriptNode";
	setAttr ".b" -type "string" "playbackOptions -min 1 -max 24 -ast 1 -aet 48 ";
	setAttr ".st" 6;
select -ne :time1;
	setAttr ".o" 1;
	setAttr ".unw" 1;
select -ne :renderPartition;
	setAttr -s 2 ".st";
select -ne :initialShadingGroup;
	setAttr ".ro" yes;
select -ne :initialParticleSE;
	setAttr ".ro" yes;
select -ne :defaultShaderList1;
	setAttr -s 2 ".s";
select -ne :postProcessList1;
	setAttr -s 2 ".p";
select -ne :defaultRenderingList1;
select -ne :renderGlobalsList1;
select -ne :defaultResolution;
	setAttr ".pa" 1;
select -ne :hardwareRenderGlobals;
	setAttr ".ctrs" 256;
	setAttr ".btrs" 512;
select -ne :hardwareRenderingGlobals;
	setAttr ".otfna" -type "stringArray" 18 "NURBS Curves" "NURBS Surfaces" "Polygons" "Subdiv Surfaces" "Particles" "Fluids" "Image Planes" "UI:" "Lights" "Cameras" "Locators" "Joints" "IK Handles" "Deformers" "Motion Trails" "Components" "Misc. UI" "Ornaments"  ;
	setAttr ".otfva" -type "Int32Array" 18 0 1 1 1 1 1
		 1 0 0 0 0 0 0 0 0 0 0 0 ;
select -ne :defaultHardwareRenderGlobals;
	setAttr ".fn" -type "string" "im";
	setAttr ".res" -type "string" "ntsc_4d 646 485 1.333";
select -ne :ikSystem;
	setAttr -s 4 ".sol";
connectAttr "polyColorPerVertex1.out" "pPlaneShape1.i";
relationship "link" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "link" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialShadingGroup.message" ":defaultLightSet.message";
relationship "shadowLink" ":lightLinker1" ":initialParticleSE.message" ":defaultLightSet.message";
connectAttr "layerManager.dli[0]" "defaultLayer.id";
connectAttr "renderLayerManager.rlmi[0]" "defaultRenderLayer.rlid";
connectAttr ":mentalrayGlobals.msg" ":mentalrayItemsList.glb";
connectAttr ":miDefaultOptions.msg" ":mentalrayItemsList.opt" -na;
connectAttr ":miDefaultFramebuffer.msg" ":mentalrayItemsList.fb" -na;
connectAttr ":miDefaultOptions.msg" ":mentalrayGlobals.opt";
connectAttr ":miDefaultFramebuffer.msg" ":mentalrayGlobals.fb";
connectAttr "polyPlane1.out" "createColorSet1.ig";
connectAttr "createColorSet1.og" "polyColorPerVertex1.ip";
connectAttr "pPlaneShape1.iog" ":initialShadingGroup.dsm" -na;
connectAttr "defaultRenderLayer.msg" ":defaultRenderingList1.r" -na;
// End of exampleScene.ma

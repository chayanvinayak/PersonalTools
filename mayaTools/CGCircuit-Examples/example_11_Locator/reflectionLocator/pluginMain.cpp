#include "reflectionLocator.h"

#include <maya/MFnPlugin.h>

MStatus initializePlugin( MObject obj )
{
    MStatus status;

    MFnPlugin fnPlugin( obj, "Chad Vernon", "1.0", "Any" );

    status = fnPlugin.registerNode( "reflection", ReflectionLocator::id, ReflectionLocator::creator,
								  ReflectionLocator::initialize, MPxNode::kLocatorNode );
    CHECK_MSTATUS_AND_RETURN_IT( status );

    
    return MS::kSuccess;
}


MStatus uninitializePlugin( MObject obj )
{
    MStatus status;

    MFnPlugin fnPlugin( obj );

    status = fnPlugin.deregisterNode( ReflectionLocator::id );
    CHECK_MSTATUS_AND_RETURN_IT( status );

    return MS::kSuccess;
}
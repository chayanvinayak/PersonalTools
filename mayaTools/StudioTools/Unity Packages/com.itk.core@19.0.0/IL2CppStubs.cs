using System;

namespace ITK
{

    public static class IL2CppStubs
    {
        public static void ForceAOT()
        {
            try 
            {
                // for generics with value type parameters, we need to force a static call so AOT will generate code.
                Depend.OnProvided<Chirality>(null, "", DependFlags.None);
            } 
            catch (Exception)
            {
                // eat it.
            }
        }
    }
}

# com.protokit.export

This package is helpful for projects that export multiple packages.  While protokit/upm is the preferred package distribution method, it's easy to also support old school unitypackages as well.

## Usage
### Creating an export asset
This file is where you specify a common version, and define package folders.  The editor supports various commands to improve your workflow

Create -> Protokit -> Package Export

Specify the Package Prefix common to all of your packages.

### Defining Unity Packages
If you want to export to UnityPackage format, you need to define the name, path, and dependent packages to include.

### Export *.unityPackage
This button will export all of the defined unity packages

### Open Unity Package Folder
For convenience, you can open folder packages were exported into.

### Update package.json versions
If you're trying to maintain a common version across many projects, it's tedious to update versions manually.  This button disovers all upm packages and does two things.

1) If the package name starts with this package prefix, it will update the package version.
2) If the package depends on a package that starts with your package prefix, it will update the dependency version.

### Validate UPM Dependencies
This walks the dependency graph, defined by all of the package.json in your project, and verifies that no dependency is missing.
This prevents a typo in a dependency name from only being discovered after you publish.

### Publush to UPM
If 'Publish Dry Run' is checked, it will publish with --dry-run, which can find errors, but doesn't actually publish.

Otherwise, it publishes to the internal protokit UPM server.

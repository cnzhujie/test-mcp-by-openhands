# Issue: AttributeError when running MCP server

## Problem Description
When running the MCP server with `python main.py`, the following error occurs:

```
AttributeError: 'Server' object has no attribute 'initialization_options'. Did you mean: 'create_initialization_options'?
```

## Error Traceback
```
File "/private/tmp/test-mcp-by-openhands/volcengine-search-mcp/main.py", line 598, in run
    self.server.initialization_options
AttributeError: 'Server' object has no attribute 'initialization_options'. Did you mean: 'create_initialization_options'?
```

## Root Cause
The `Server` class from the MCP library does not have an `initialization_options` attribute. Instead, it has a `create_initialization_options()` method that should be called to create the initialization options.

## Current Code (Line 598)
```python
self.server.initialization_options
```

## Expected Fix
The code should call the `create_initialization_options()` method instead of accessing a non-existent attribute.

## Impact
- **Severity**: High - The server cannot start
- **Priority**: High - Blocks all functionality
- **Affected Users**: All users trying to run the MCP server

## Steps to Reproduce
1. Install dependencies: `pip install -r requirements.txt`
2. Run the server: `python main.py`
3. Observe the AttributeError

## Environment
- Python: 3.13.0
- MCP library: 1.25.0
- Operating System: macOS

## Proposed Solution
Replace `self.server.initialization_options` with `self.server.create_initialization_options()`.

## Additional Notes
The `create_initialization_options()` method signature is:
```python
def create_initialization_options(self, 
    notification_options: 'NotificationOptions | None' = None, 
    experimental_capabilities: 'dict[str, dict[str, Any]] | None' = None
) -> 'InitializationOptions'
```
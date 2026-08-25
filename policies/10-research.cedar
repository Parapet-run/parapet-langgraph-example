// Research assistant: it reads and summarizes; it does not run code.
@id("execute_code_denied")
forbid (principal, action == Action::"tool_call", resource)
when { context has tool_name && context.tool_name == "execute_code" };

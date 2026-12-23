# Run child process

**State:** ghost  
**Trigger:** User explicitly launches a command with a selected profile.  
**Input:** Profile name, executable and argument vector.  
**Movement:** Unlock → select one profile → construct child environment via OS API → launch without shell evaluation → inherit/relay output → return exit status.  
**Output:** Child runs with selected values and inherited parent environment.  
**Failure boundary:** Do not print final environment; do not place secrets in argv; child spawn errors disclose no values.  
**Canonical sources:**
- [docs/security/cli-secret-exposure.md](../../docs/security/cli-secret-exposure.md)
- [v1/06-environment-workflows/PLAN.md](../../v1/06-environment-workflows/PLAN.md)

**Evidence:** No executable path exists at the documentation baseline.

# FND-010 Permissions and Data Handling

| Capability | Permission |
|---|---|
| Read caller-supplied statements, rationale and evidence metadata | Input only |
| Link statements to supplied evidence identifiers | In-memory only |
| Retrieve or authenticate evidence sources | None |
| Call external AI models or services | None |
| Approve or execute a decision | None |
| Write to operational mobility systems | None |
| Network, filesystem or database access | None |
| Persist audit records | None |

## Host responsibilities
The host must enforce authentication, authorisation, tenant isolation, data minimisation, access controls, secure audit retention and appropriate human decision authority. It must not treat this Skill's output as an approval or verification certificate.

## Data rights
Use only evidence, datasets, standards and content whose licences or documented permissions allow the intended use. Public availability alone is not permission. Examples are synthetic.

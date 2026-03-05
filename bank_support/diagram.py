"""
Generate the architecture diagram as a Mermaid markdown file and (optionally)
render to PNG using the mermaid CLI.

Usage:
    python -m bank_support.diagram        # writes diagram.md
"""

MERMAID_DIAGRAM = """\
```mermaid
%%{ init: { 'theme': 'base', 'themeVariables': { 'primaryColor': '#4A90D9', 'edgeLabelBackground': '#fff' } } }%%

graph TD
    A["👤 Customer Query"] --> B["🔀 Router Agent<br/><i>Classifies query category</i>"]

    B -->|"technical"| C["🔧 Technical Support Agent"]
    B -->|"billing"| D["💳 Billing Support Agent"]
    B -->|"general"| E["ℹ️ General Support Agent"]
    B -->|"escalate"| F["🧑‍💼 Escalation Handler<br/><i>Hand-off to human</i>"]
    B -->|"off_topic"| G["🚫 Off-Topic Handler<br/><i>Polite rejection</i>"]

    C -->|"needs data"| H["🛠️ Tool Node<br/><i>lookup_account<br/>check_system_status</i>"]
    D -->|"needs data"| H
    E -->|"needs data"| H

    H -->|"result"| C
    H -->|"result"| D
    H -->|"result"| E

    C --> I["✅ Final Response"]
    D --> I
    E --> I
    F --> I
    G --> I

    %% Styling
    classDef router fill:#4A90D9,stroke:#2C3E50,color:#fff,stroke-width:2px
    classDef specialist fill:#7B68EE,stroke:#2C3E50,color:#fff,stroke-width:2px
    classDef tool fill:#F39C12,stroke:#2C3E50,color:#fff,stroke-width:2px
    classDef escalation fill:#E74C3C,stroke:#2C3E50,color:#fff,stroke-width:2px
    classDef offtopic fill:#95A5A6,stroke:#2C3E50,color:#fff,stroke-width:2px
    classDef response fill:#2ECC71,stroke:#2C3E50,color:#fff,stroke-width:2px

    class B router
    class C,D,E specialist
    class H tool
    class F escalation
    class G offtopic
    class I response
```

## Node Descriptions

| Node | Description |
|------|-------------|
| **Router Agent** | Receives every incoming query. Uses an LLM to classify it into one of five categories: `technical`, `billing`, `general`, `escalate`, or `off_topic`. |
| **Technical Support Agent** | Handles mobile app bugs, login issues, error messages, device compatibility. Has access to tools. |
| **Billing Support Agent** | Handles fees, charges, transactions, refunds, plan changes. Has access to tools. |
| **General Support Agent** | Handles branch hours, account types, bank policies, general FAQs. Has access to tools. |
| **Tool Node** | Executes tool calls made by specialist agents (`lookup_account`, `check_system_status`). Returns results back to the calling agent. |
| **Escalation Handler** | Generates a ticket ID and informs the customer they will be connected to a human agent. |
| **Off-Topic Handler** | Politely informs the customer that the query is outside the scope of banking support. |

## Data Flow

1. Customer sends a message.
2. **Router Agent** classifies the intent (pure LLM call, no tools).
3. Based on classification, the graph routes to the appropriate specialist.
4. The specialist agent generates a response. If it decides it needs external data (e.g., account info), it makes a **tool call**.
5. The **Tool Node** executes the tool and returns the result.
6. The specialist incorporates the tool result into its final answer.
7. If the specialist has no more tool calls, the response is returned to the user.
"""

if __name__ == "__main__":
    output_path = "architecture_diagram.md"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(MERMAID_DIAGRAM)
    print(f"✅ Diagram written to {output_path}")
    print("   Open it in any Mermaid-compatible viewer (GitHub, VS Code extension, etc.)")

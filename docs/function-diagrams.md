# Function diagrams

How data flows through each user-defined function in `Mapping/Mapping.mfd`. Grey boxes are data, blue boxes are MapForce functions or components, green boxes are the output.

Every function starts with the same **gate**: `equal(Key, "<name>")` drives a filter, so only the entries with the function's own key pass.

## Main mapping

```mermaid
flowchart LR
    IN[("Input_Entries.xml")]:::data --> G{{"12 user-defined functions<br/>each one filters its own key"}}:::fn
    G --> V["Variable collects all results<br/>Entry, Entry 2 ... Entry 12"]:::fn
    V --> OUT[("Output_Entries.xml")]:::out
    classDef data fill:#f1efe8,stroke:#8a92a3,color:#141a26
    classDef fn fill:#e3f2f1,stroke:#0d5c63,color:#12302f
    classDef out fill:#e5f4ec,stroke:#1d7a4a,color:#0f4a2b
```

## 0. SubString

```mermaid
flowchart LR
    E["Entry"]:::data --> F{{"filter<br/>Key = SubString"}}:::fn --> S["substring(Value, 2, 6)"]:::fn --> O["Value: BCDEFG"]:::out
    classDef data fill:#f1efe8,stroke:#8a92a3,color:#141a26
    classDef fn fill:#e3f2f1,stroke:#0d5c63,color:#12302f
    classDef out fill:#e5f4ec,stroke:#1d7a4a,color:#0f4a2b
```

## 1. CountValues

```mermaid
flowchart LR
    E["Entry"]:::data --> F{{"filter<br/>Key = CountValues"}}:::fn --> C["count(Value)"]:::fn --> T["string()"]:::fn --> O["Value: 3"]:::out
    classDef data fill:#f1efe8,stroke:#8a92a3,color:#141a26
    classDef fn fill:#e3f2f1,stroke:#0d5c63,color:#12302f
    classDef out fill:#e5f4ec,stroke:#1d7a4a,color:#0f4a2b
```

## 2. Splitting

```mermaid
flowchart LR
    E["Entry"]:::data --> F{{"filter<br/>Key = Splitting"}}:::fn --> T["tokenize(Value, ' ')"]:::fn --> O["5 Values<br/>one per word"]:::out
    classDef data fill:#f1efe8,stroke:#8a92a3,color:#141a26
    classDef fn fill:#e3f2f1,stroke:#0d5c63,color:#12302f
    classDef out fill:#e5f4ec,stroke:#1d7a4a,color:#0f4a2b
```

## 3. CountAllUppercaseCharacters

```mermaid
flowchart LR
    E["Entry"]:::data --> F{{"filter<br/>Key = CountAllUpper..."}}:::fn --> T["tokenize-regexp<br/>(Value, '[^A-Z]+')"]:::fn
    T -->|"uppercase chunks"| L["string-length()<br/>per chunk"]:::fn --> S["sum()"]:::fn --> O["Value: 1"]:::out
    classDef data fill:#f1efe8,stroke:#8a92a3,color:#141a26
    classDef fn fill:#e3f2f1,stroke:#0d5c63,color:#12302f
    classDef out fill:#e5f4ec,stroke:#1d7a4a,color:#0f4a2b
```

## 4. DuplicateEntry

```mermaid
flowchart LR
    E["Entry"]:::data --> F{{"filter<br/>Key = DuplicateEntry"}}:::fn --> R["replicate-item(Entry, 2)<br/>non-inlined UDF"]:::fn --> O["2 identical Entries<br/>Key and Value mapped"]:::out
    classDef data fill:#f1efe8,stroke:#8a92a3,color:#141a26
    classDef fn fill:#e3f2f1,stroke:#0d5c63,color:#12302f
    classDef out fill:#e5f4ec,stroke:#1d7a4a,color:#0f4a2b
```

## 5. FormatDate

```mermaid
flowchart LR
    E["Entry"]:::data --> F{{"filter<br/>Key = FormatDate"}}:::fn
    F --> D["substring 1-2<br/>day"]:::fn
    F --> M["substring 4-5<br/>month"]:::fn
    F --> Y["substring 7-10<br/>year"]:::fn
    M --> C["concat(month, '/', day, '/', year)"]:::fn
    D --> C
    Y --> C
    C --> O["Value: 07/20/2023"]:::out
    classDef data fill:#f1efe8,stroke:#8a92a3,color:#141a26
    classDef fn fill:#e3f2f1,stroke:#0d5c63,color:#12302f
    classDef out fill:#e5f4ec,stroke:#1d7a4a,color:#0f4a2b
```

## 6. Sum

```mermaid
flowchart LR
    E["4 Entries<br/>3, 6, 2, 9"]:::data --> F{{"filter<br/>Key = Sum"}}:::fn --> S["sum(Value)"]:::fn --> O["1 Entry<br/>Value: 20"]:::out
    K["constant 'Sum'"]:::fn -->|"Key"| O
    classDef data fill:#f1efe8,stroke:#8a92a3,color:#141a26
    classDef fn fill:#e3f2f1,stroke:#0d5c63,color:#12302f
    classDef out fill:#e5f4ec,stroke:#1d7a4a,color:#0f4a2b
```

## 7. RemoveLeadingZeros

```mermaid
flowchart LR
    E["Entry<br/>0000.010"]:::data --> F{{"filter<br/>Key = RemoveLeadingZeros"}}:::fn
    F --> B["substring-before('.')<br/>0000"]:::fn --> N["number() then string()<br/>0"]:::fn
    F --> A["substring-after('.')<br/>010 (kept as text)"]:::fn
    N --> C["concat(int, '.', decimals)"]:::fn
    A --> C
    C --> O["Value: 0.010"]:::out
    classDef data fill:#f1efe8,stroke:#8a92a3,color:#141a26
    classDef fn fill:#e3f2f1,stroke:#0d5c63,color:#12302f
    classDef out fill:#e5f4ec,stroke:#1d7a4a,color:#0f4a2b
```

## 8. Pattern

```mermaid
flowchart LR
    E["Entry<br/>5 codes"]:::data --> F1{{"filter 1<br/>Key = Pattern"}}:::fn --> M["match-pattern(Value,<br/>'.*[0-9]{4,}.*')"]:::fn
    F1 -->|"Value"| F2{{"filter 2"}}:::fn
    M -->|"bool"| F2
    F2 -->|"on-true"| O["B43252, C1244"]:::out
    classDef data fill:#f1efe8,stroke:#8a92a3,color:#141a26
    classDef fn fill:#e3f2f1,stroke:#0d5c63,color:#12302f
    classDef out fill:#e5f4ec,stroke:#1d7a4a,color:#0f4a2b
```

## 9. SortNumericValues

```mermaid
flowchart LR
    E["Entry<br/>14, 6, 3, 532, 99, 4, 6"]:::data --> F{{"filter<br/>Key = SortNumeric"}}:::fn --> N["number(Value)"]:::fn
    N -->|"item + key"| S["sort<br/>numeric, ascending"]:::fn --> O["3, 4, 6, 6, 14, 99, 532"]:::out
    classDef data fill:#f1efe8,stroke:#8a92a3,color:#141a26
    classDef fn fill:#e3f2f1,stroke:#0d5c63,color:#12302f
    classDef out fill:#e5f4ec,stroke:#1d7a4a,color:#0f4a2b
```

## 10 and 11. Endboss_Test_1 and Endboss_Test_2

Main flow, the same for both tests:

```mermaid
flowchart LR
    E["Entry<br/>(3) or ((4)(2))"]:::data --> F{{"filter<br/>Key = Endboss_Test_n"}}:::fn --> T["tokenize-by-length<br/>(Value, 1)"]:::fn
    T -->|"one character"| P["ProcessChar(c)"]:::fn --> J["string-join(…, '')"]:::fn
    J --> C{{"cleanup filter<br/>string-length > 0"}}:::fn --> O["expanded string"]:::out
    classDef data fill:#f1efe8,stroke:#8a92a3,color:#141a26
    classDef fn fill:#e3f2f1,stroke:#0d5c63,color:#12302f
    classDef out fill:#e5f4ec,stroke:#1d7a4a,color:#0f4a2b
```

Helper functions:

```mermaid
flowchart LR
    subgraph ProcessChar
      c["c"]:::data --> M["match-pattern(c, '[0-9]')"]:::fn
      M -->|"true"| X["Expand(number(c))"]:::fn
      M -->|"false"| K["c unchanged<br/>( or )"]:::fn
    end
    subgraph Expand
      n["n"]:::data --> Q{"n = 1 ?"}:::fn
      Q -->|"yes"| One["'1'"]:::out
      Q -->|"no"| R["'(' + Expand(n-1) + ')(' + Expand(n-1) + ')'<br/>recursive, non-inlined"]:::fn
    end
    classDef data fill:#f1efe8,stroke:#8a92a3,color:#141a26
    classDef fn fill:#e3f2f1,stroke:#0d5c63,color:#12302f
    classDef out fill:#e5f4ec,stroke:#1d7a4a,color:#0f4a2b
```

Example: `Expand(2)` = `(1)(1)`, `Expand(3)` = `((1)(1))((1)(1))`, so `(3)` becomes `(((1)(1))((1)(1)))`.

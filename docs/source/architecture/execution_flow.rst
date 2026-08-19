Execution Flow
==============

The following diagram illustrates the typical lifecycle of a StatAnim
visualization.

.. mermaid::

   flowchart TD
       A[User creates Manim Scene] --> B[Create StatAnim component]
       B --> C[Configuration]
       C --> D[Data binding]
       D --> E[Build geometry]

       E --> F[Apply theme and material]
       F --> G[Add labels and UI]
       G --> H[Add component to Scene]

       H --> I[animate_build]
       I --> J[animate_update]
       J --> K[animate_highlight]
       K --> L[animate_exit]

       L --> M[Manim Renderer]
       M --> N[Video / Image]
---
name: Rational Precision
colors:
  surface: '#0b1326'
  surface-dim: '#0b1326'
  surface-bright: '#31394d'
  surface-container-lowest: '#060e20'
  surface-container-low: '#131b2e'
  surface-container: '#171f33'
  surface-container-high: '#222a3d'
  surface-container-highest: '#2d3449'
  on-surface: '#dae2fd'
  on-surface-variant: '#c2c6d6'
  inverse-surface: '#dae2fd'
  inverse-on-surface: '#283044'
  outline: '#8c909f'
  outline-variant: '#424754'
  surface-tint: '#adc6ff'
  primary: '#adc6ff'
  on-primary: '#002e6a'
  primary-container: '#4d8eff'
  on-primary-container: '#00285d'
  inverse-primary: '#005ac2'
  secondary: '#b7c8e1'
  on-secondary: '#213145'
  secondary-container: '#3a4a5f'
  on-secondary-container: '#a9bad3'
  tertiary: '#ffb786'
  on-tertiary: '#502400'
  tertiary-container: '#df7412'
  on-tertiary-container: '#461f00'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#d8e2ff'
  primary-fixed-dim: '#adc6ff'
  on-primary-fixed: '#001a42'
  on-primary-fixed-variant: '#004395'
  secondary-fixed: '#d3e4fe'
  secondary-fixed-dim: '#b7c8e1'
  on-secondary-fixed: '#0b1c30'
  on-secondary-fixed-variant: '#38485d'
  tertiary-fixed: '#ffdcc6'
  tertiary-fixed-dim: '#ffb786'
  on-tertiary-fixed: '#311400'
  on-tertiary-fixed-variant: '#723600'
  background: '#0b1326'
  on-background: '#dae2fd'
  surface-variant: '#2d3449'
typography:
  display-sm:
    fontFamily: Inter
    fontSize: 24px
    fontWeight: '600'
    lineHeight: 32px
    letterSpacing: -0.02em
  headline-sm:
    fontFamily: Inter
    fontSize: 18px
    fontWeight: '600'
    lineHeight: 24px
    letterSpacing: -0.01em
  body-md:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: '400'
    lineHeight: 20px
  body-sm:
    fontFamily: Inter
    fontSize: 13px
    fontWeight: '400'
    lineHeight: 18px
  label-md:
    fontFamily: Inter
    fontSize: 12px
    fontWeight: '500'
    lineHeight: 16px
    letterSpacing: 0.01em
  label-xs:
    fontFamily: Inter
    fontSize: 11px
    fontWeight: '600'
    lineHeight: 14px
    letterSpacing: 0.05em
  mono-sm:
    fontFamily: JetBrains Mono
    fontSize: 12px
    fontWeight: '400'
    lineHeight: 16px
rounded:
  sm: 0.125rem
  DEFAULT: 0.25rem
  md: 0.375rem
  lg: 0.5rem
  xl: 0.75rem
  full: 9999px
spacing:
  unit: 4px
  compact-padding: 4px 8px
  comfortable-padding: 8px 12px
  gutter: 1px
  sidebar-width: 240px
  toolbar-height: 40px
---

## Brand & Style
The design system is engineered for professional AI resource management, emphasizing utility and information density over decorative flair. It targets power users who require oversight of token usage, model performance, and cost allocation.

The aesthetic is **Rational and Minimalist**, drawing from the utilitarian efficiency of spreadsheet software and the sleek, focused environment of modern development tools. It prioritizes clarity through alignment, thin borders, and a restricted color palette. The emotional response is one of control, precision, and institutional reliability.

## Colors
This design system utilizes a "Dark Mode First" approach to reduce eye strain during prolonged monitoring tasks. The palette is dominated by deep navy and slate grays, providing a neutral backdrop that allows data points to remain the focus.

- **Primary Blue:** Reserved strictly for primary actions, active navigation states, and critical interactive elements.
- **Functional Palette:** Success, Warning, and Error colors are used with high saturation but small footprints (indicators/pips) to signal system status without cluttering the visual field.
- **Borders:** Instead of shadows, `border_subtle` is the primary tool for defining hierarchy and containment.

## Typography
Typography is optimized for legibility at small scales. **Inter** is the primary typeface for its exceptional clarity in data-heavy environments. 

- **Base Size:** The standard UI size is 13px/14px. 
- **Labels:** 11px and 12px sizes are used extensively for table headers, metadata, and small widget captions to maximize vertical space.
- **Monospace:** Use a monospaced font for token counts, ID strings, and numerical data in tables to ensure vertical alignment of digits.

## Layout & Spacing
The layout follows a **Fixed-Grid / Split-Pane** philosophy. Surfaces are divided by 1px borders rather than wide gutters to preserve screen real estate.

- **Split-Pane:** Content is organized into functional zones (Navigation, List/Explorer, Detail View). These panes should be resizable.
- **Density:** The "Compact" setting is the default, using a 4px base unit. 
- **Toolbars:** Horizontal toolbars should be strictly 40px in height, containing iconography and small text buttons.
- **Alignment:** All elements must snap to a strict 4px grid. Text within cells should have a consistent 8px inset from borders.

## Elevation & Depth
Depth is communicated through **Tonal Layering** and **Borders** rather than shadows.

- **Level 0 (Background):** The darkest shade, used for the main application frame.
- **Level 1 (Panels):** Slightly lighter navy, used for sidebars and secondary content areas.
- **Level 2 (In-set Cells):** Used for input fields and table rows to create a "punched-in" look.
- **Interaction:** Hover states should use a subtle lightening of the background color (approx. 5-8% increase in lightness) and a more pronounced border color.

## Shapes
Shapes are geometric and disciplined. 
- **Corners:** Use a global 4px (`rounded-sm`) radius for most components including buttons, inputs, and panel containers.
- **Inner elements:** Elements nested within 4px containers (like progress bar fills) should use a 2px radius to maintain visual harmony.
- **Avoid:** Circular "pill" shapes are discouraged except for status indicators (pips).

## Components
Consistent implementation of these components ensures a professional, tool-like feel.

### Data Tables
- **Headers:** 1px bottom border, `label-xs` typography, sorted column indicated by a primary-colored chevron.
- **Rows:** 1px bottom border. Hover state background: `#2D3748`.
- **Cells:** Use `mono-sm` for all numerical data. High-alignment (right-aligned for numbers, left for text).

### Buttons & Inputs
- **Buttons:** 32px height for standard, 24px for compact. Solid primary for main actions; ghost/outline for secondary.
- **Input Fields:** Darker background than the parent panel, 1px border. Focus state: Primary color 1px solid border with 0px glow.

### Sidebars & Navigation
- **Collapsible Panes:** Use a 1px vertical divider with a subtle toggle handle.
- **Nav Items:** High contrast text for active state with a 2px vertical "active" bar on the left edge.

### Widgets
- **Usage Gauges:** Simple horizontal bar charts. Avoid circular "donut" charts to save vertical space.
- **Information Density:** Use "Key: Value" pairs in `label-md` for quick scanning within widgets.
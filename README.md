# 점메추 (Jeommechu) - Generated Product Specification

## 1. Purpose and Problem Statement
* [cite_start]**Purpose:** 점메추 is a location-based mobile dining recommendation application designed to eliminate "decision fatigue" for users seeking meals[cite: 1]. [cite_start]It streamlines the restaurant selection process by combining category preferences with a robust "Negative Filtering" system, allowing users to explicitly exclude unwanted ingredients or menu items[cite: 2].
* [cite_start]**Problem Statement:** Modern users, particularly students and office workers, face an overwhelming number of dining options and information overload from existing map services[cite: 3]. [cite_start]This leads to wasted time and stress during limited lunch hours or social gatherings[cite: 4].
* [cite_start]**Solution:** 점메추 solves this by curating options based on immediate context (location, vibe) and specific dietary avoidances, delivering a faster, more satisfactory decision[cite: 5].

## 2. Target Users and Primary Scenarios
### Target Users
* [cite_start]**Office Workers:** Individuals with limited lunch breaks (1 hour) who need quick decision-making near their workplace[cite: 6].
* [cite_start]**Students:** Cost-conscious users seeking "cost-effective" or "quantity-heavy" meals near campus[cite: 7].
* [cite_start]**Couples/Social Groups:** Users looking for specific atmospheres (e.g., quiet, dating spots) while avoiding shared disliked foods[cite: 8].

### Primary Scenarios
* [cite_start]**The "Hurry Up" Lunch:** A worker walks out of the office, opens the app, selects "Solo Dining" and "Katsudon," excludes "Spicy," and receives a recommendation within 30 seconds[cite: 9].
* [cite_start]**The Picky Eater:** A user wants dinner but hates cucumbers and raw fish[cite: 10]. [cite_start]They select "Japanese" but add "Cucumber" and "Sashimi" to the exclusion list to find a cooked Japanese meal option safely[cite: 11].

## 3. Core Functional Requirements
### Location Services
* [cite_start]**Real-time Positioning:** Automatically retrieves the user's current latitude and longitude upon launch[cite: 12].
* [cite_start]**Radius Adjustment:** Users can toggle the search radius between 300m (Walking 5 min), 500m (Walking 10 min), and 1km (Vehicle access)[cite: 13].

### Category and Vibe Filtering
* [cite_start]**Cuisine Tags:** Korean, Chinese, Japanese, Western, Asian, Snack/Bunsik, Fast Food[cite: 14].
* [cite_start]**Vibe/Situation Tags:** Solo Dining (Honbab), Date, Cost-Effective, Group Gathering, Quiet, No Waiting[cite: 15].

### Negative Filtering (Core Feature)
* [cite_start]**Keyword Exclusion:** Users can input specific text (e.g., "Mala", "Flour", "Fish") to exclude restaurants where these keywords appear in the menu or primary tags[cite: 16].
* [cite_start]**Preset Exclusions:** Quick-toggle buttons for common allergens or dislikes (e.g., Cucumber, Cilantro, Spicy)[cite: 17].

### Recommendation Modes
* [cite_start]**Roulette Mode:** A gamified view that randomly selects one restaurant from the filtered pool to force a decision[cite: 18].
* [cite_start]**List Mode:** A standard vertical scroll view sorted by Distance or Rating[cite: 19].

## 4. Data Models and Workflows
### Data Models

**Restaurant Entity**
```typescript
interface Restaurant {
  id: string;
  name: string;
  category: 'Korean' | 'Japanese' | 'Chinese' | 'Western' | etc;
  location: { latitude: number; longitude: number };
  tags: string[]; // e.g., ["Honbab", "Date"]
  menus: Array<{ name: string; price: number }>;
  rating: number; // 0.0 to 5.0
  images: string[];
}
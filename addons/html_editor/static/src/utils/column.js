import { closestElement } from "./dom_traversal";

/**
 * Creates the DOM structure for the grid (Container > Row > Cols).
 * @param {Document} doc
 * @param {number} numberOfColumns
 * @param {Node} anchorNode - Used to check if we are nesting inside an existing .container
 * @returns {{ container: HTMLElement, columns: HTMLElement[] }}
 */
export function createGrid(doc, numberOfColumns, anchorNode) {
    const container = doc.createElement("div");
    if (!closestElement(anchorNode, ".container")) {
        container.classList.add("container");
    }
    container.classList.add("o_text_columns", "o-contenteditable-false");
    const row = doc.createElement("div");
    row.classList.add("row");
    container.append(row);
    const columnSize = Math.floor(12 / numberOfColumns);
    const columns = [];
    for (let i = 0; i < numberOfColumns; i++) {
        const column = doc.createElement("div");
        column.classList.add(`col-${columnSize}`, "o-contenteditable-true");
        row.append(column);
        columns.push(column);
    }
    return { container, columns };
}

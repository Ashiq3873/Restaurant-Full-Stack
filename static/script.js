// static/script.js

function addRow() {

    let tableBody =
        document.getElementById("tableBody");

    let row = `

        <tr>

            <td>
                <input type="text"
                       class="itemName"
                       placeholder="Food Name">
            </td>

            <td>
                <input type="number"
                       class="qty"
                       value="1"
                       min="1">
            </td>

            <td>
                <input type="number"
                       class="price"
                       value="0"
                       min="0">
            </td>

            <td class="rowTotal">
                ₹0
            </td>

            <td>
                <button class="delete-btn"
                        onclick="deleteRow(this)">
                    ❌
                </button>
            </td>

        </tr>
    `;

    tableBody.innerHTML += row;

    attachEvents();
}

function deleteRow(button) {

    button.parentElement
          .parentElement
          .remove();

    calculateGrandTotal();
}

function attachEvents() {

    let rows =
        document.querySelectorAll("#tableBody tr");

    rows.forEach(row => {

        let qty =
            row.querySelector(".qty");

        let price =
            row.querySelector(".price");

        qty.oninput =
            () => calculateRow(row);

        price.oninput =
            () => calculateRow(row);
    });
}

function calculateRow(row) {

    let qty =
        Number(row.querySelector(".qty").value);

    let price =
        Number(row.querySelector(".price").value);

    let total = qty * price;

    row.querySelector(".rowTotal")
        .innerText = `₹${total}`;

    calculateGrandTotal();
}

function calculateGrandTotal() {

    let totals =
        document.querySelectorAll(".rowTotal");

    let grandTotal = 0;

    totals.forEach(total => {

        grandTotal += Number(
            total.innerText.replace("₹", "")
        );
    });

    document.getElementById("grandTotal")
        .innerText =
        `Grand Total: ₹${grandTotal}`;
}

attachEvents();

async function submitBill() {

    let customerName =
        document.getElementById("customerName")
            .value;

    let customerPhone =
        document.getElementById("customerPhone")
            .value;

    if (customerName === "" ||
        customerPhone === "") {

        alert("Please fill customer details");

        return;
    }

    let rows =
        document.querySelectorAll("#tableBody tr");

    let items = [];

    rows.forEach(row => {

        items.push({

            item_name:
                row.querySelector(".itemName").value,

            quantity:
                row.querySelector(".qty").value,

            price:
                row.querySelector(".price").value,

            total:
                row.querySelector(".rowTotal")
                    .innerText
                    .replace("₹", "")
        });
    });

    let grandTotal =
        document.getElementById("grandTotal")
            .innerText
            .replace("Grand Total: ₹", "");

    let response =
        await fetch("/generate_bill", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                customer_name: customerName,

                customer_phone: customerPhone,

                items: items,

                grand_total: grandTotal
            })
        });

    let blob = await response.blob();

    let link =
        document.createElement("a");

    link.href =
        window.URL.createObjectURL(blob);

    link.download =
        `${customerName}_bill.pdf`;

    link.click();
}
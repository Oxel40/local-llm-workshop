"""Render an invoice as a plain-text table."""


def fmt(amount):
    # 12345.5 -> "12 345.50" (Swedish style thousands separator)
    whole, _, frac = ("%.2f" % amount).partition(".")
    sign = "-" if whole.startswith("-") else ""
    whole = whole.lstrip("-")
    groups = []
    while whole:
        groups.insert(0, whole[-3:])
        whole = whole[:-3]
    return "%s%s.%s" % (sign, " ".join(groups), frac)


def render_text(invoice, totals):
    out = []
    out.append("Invoice for: %s" % invoice.customer)
    out.append("")
    out.append("%-30s %5s %12s %5s %12s" % ("Description", "Qty", "Unit price", "VAT", "Net"))
    out.append("-" * 68)
    for line in invoice.lines:
        out.append(
            "%-30s %5d %12s %4d%% %12s"
            % (
                line.description[:30],
                line.quantity,
                fmt(line.unit_price),
                int(line.vat_rate * 100),
                fmt(line.net),
            )
        )
    out.append("-" * 68)
    out.append("%-55s %12s" % ("Subtotal", fmt(totals.subtotal)))
    if totals.discount:
        out.append("%-55s %12s" % ("Volume discount (5%)", fmt(-totals.discount)))
    for rate, vat in totals.vat_by_rate.items():
        out.append("%-55s %12s" % ("VAT %d%%" % int(rate * 100), fmt(vat)))
    out.append("%-55s %12s" % ("Total %s" % invoice.currency, fmt(totals.total)))
    return "\n".join(out) + "\n"

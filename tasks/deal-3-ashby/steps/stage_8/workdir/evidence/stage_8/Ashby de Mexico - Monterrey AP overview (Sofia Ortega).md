# Ashby Cold Chain de México: AP overview for Atlas

**Prepared by:** Sofia Ortega, Contralora · **Date:** May 2027 · **Forwarded by:** Paul Iverson (May 28)

## Entity
- Ashby Cold Chain de México, S. de R.L. de C.V. (D365 company code ACMX), Monterrey, N.L.
- Two cold-storage sites (Apodaca, Escobedo). Functional currency MXN.
- Finance team: Sofia + 3 AP analysts. SAP migration moved to 2028; staying on D365 until then.

## Volumes
- ~38,000 supplier invoices a year (2026). About 92% arrive as CFDI 4.0 XML; the rest are foreign suppliers (US, Canada).
- Payments: weekly runs through BBVA México, MXN and USD.

## What we need from any AP tool
1. Validate every CFDI 4.0 XML against SAT (status, RFC, uso de CFDI) before posting.
2. Match the complemento de pago (payment receipts) to payments.
3. Spanish user interface for the AP analysts.
4. Keep using our local CFDI provider for SAT download, or replace it.

## Timing
- We would like to start July 1, 2027 if possible.
- Paul tells us Atlas can add Monterrey to the US contract.

<!-- multistep-revenue-eval-canary-ashby-v1 -->

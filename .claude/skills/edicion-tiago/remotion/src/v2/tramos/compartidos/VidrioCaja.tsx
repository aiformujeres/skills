// VidrioCaja: tarjeta de vidrio con grosor (7 capas), bisel, reflejo, halo (`luz`), banda de brillo (`brillo`) y sombra
// de contacto. La usan T4 y T5 (tiene que ser la MISMA para que el empalme 923 -> 924 sea idéntico).
// Por ahora el código vive en src/v2/tramos/T5/Piezas.tsx y acá solo se re-exporta, para no tocar T5 (que está cerrado).
// Pendiente: la próxima vez que se abra T5, mover el cuerpo de VidrioCaja (y su tipo CajaProps) a este archivo y que
// T5/Piezas.tsx la importe desde acá.
export {VidrioCaja} from "../T5/Piezas";

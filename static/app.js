document.addEventListener('DOMContentLoaded', () => {
    // Agregar animaciones simples de entrada
    const elementos = document.querySelectorAll('.card, .btn-primary');
    elementos.forEach((elemento, indice) => {
        elemento.style.opacity = '0';
        elemento.style.animation = `desvanecerEntrada 0.5s ease-out forwards ${indice * 0.1}s`;
    });

    // Ocultar automáticamente los mensajes flash después de 5 segundos
    const mensajesAlerta = document.querySelectorAll('.alert');
    mensajesAlerta.forEach(mensaje => {
        setTimeout(() => {
            mensaje.style.transition = 'opacity 0.5s ease';
            mensaje.style.opacity = '0';
            setTimeout(() => mensaje.remove(), 500);
        }, 5000);
    });
});

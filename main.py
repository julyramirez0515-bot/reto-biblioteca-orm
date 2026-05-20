from datetime import date, timedelta
from sqlalchemy import create_engine, String, Integer, Date, ForeignKey, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session

# ==========================================
# PARTE 1: MODELADO DE DATOS
# ==========================================

class Base(DeclarativeBase):
    pass

class Autor(Base):
    """Representa al autor del libro."""
    __tablename__ = "autores"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    nemotecnico: Mapped[str] = mapped_column(String(50), nullable=False) # Nacionalidad
    tipo: Mapped[str] = mapped_column(String(50), nullable=False) # Rol del autor
    longitud: Mapped[int] = mapped_column(Integer, nullable=False) # Cantidad de obras
    
    libros: Mapped[list["Libro"]] = relationship(back_populates="autor", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Autor(nombre='{self.nombre}', nacionalidad='{self.nemotecnico}')>"


class Usuario(Base):
    """Representa a los usuarios de la biblioteca."""
    __tablename__ = "usuarios"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nombre: Mapped[str] = mapped_column(String(150), nullable=False)
    nemotecnico: Mapped[str] = mapped_column(String(150), nullable=False, unique=True) # Email
    tipo: Mapped[str] = mapped_column(String(50), nullable=False) # Perfil
    longitud: Mapped[int] = mapped_column(Integer, nullable=False) # Teléfono
    
    prestamos: Mapped[list["Préstamo"]] = relationship(back_populates="usuario")


class Libro(Base):
    """Representa el catálogo de libros."""
    __tablename__ = "libros"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nombre: Mapped[str] = mapped_column(String(200), nullable=False) # Título del libro
    nemotecnico: Mapped[str] = mapped_column(String(50), nullable=False) # Año publicación
    tipo: Mapped[str] = mapped_column(String(100), nullable=False) # Género
    longitud: Mapped[int] = mapped_column(Integer, nullable=False) # Páginas
    
    autor_id: Mapped[int] = mapped_column(ForeignKey("autores.id"), nullable=False)
    
    autor: Mapped["Autor"] = relationship(back_populates="libros")
    prestamos: Mapped[list["Préstamo"]] = relationship(back_populates="libro")

    def __repr__(self) -> str:
        return f"<Libro(titulo='{self.nombre}', genero='{self.tipo}')>"


class Préstamo(Base):
    """Gestión de transacciones de préstamos."""
    __tablename__ = "prestamos"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False) # Identificador del préstamo
    nemotecnico: Mapped[str] = mapped_column(String(50), nullable=False, unique=True) # Folio
    tipo: Mapped[str] = mapped_column(String(50), nullable=False) # Estado: 'Activo' o 'Devuelto'
    longitud: Mapped[int] = mapped_column(Integer, nullable=False) # Días de duración
    
    fecha_prestamo: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_devolucion: Mapped[date] = mapped_column(Date, nullable=False)
    
    libro_id: Mapped[int] = mapped_column(ForeignKey("libros.id"), nullable=False)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), nullable=False)
    
    libro: Mapped["Libro"] = relationship(back_populates="prestamos")
    usuario: Mapped["Usuario"] = relationship(back_populates="prestamos")


# ==========================================
# PARTE 2 Y 3: FUNCIONALIDADES Y EJEMPLOS
# ==========================================

engine = create_engine("sqlite:///:memory:", echo=False)
Base.metadata.create_all(engine)

with Session(engine) as session:
    print("\n--- INSERTANDO DATOS (3 Autores, 5 Libros, Usuarios) ---")
    
    autor1 = Autor(nombre="Gabriel García Márquez", nemotecnico="Colombiana", tipo="Principal", longitud=10)
    autor2 = Autor(nombre="J.K. Rowling", nemotecnico="Británica", tipo="Principal", longitud=7)
    autor3 = Autor(nombre="George Orwell", nemotecnico="Británica", tipo="Principal", longitud=5)
    
    session.add_all([autor1, autor2, autor3])
    session.commit()

    libros = [
        Libro(nombre="Cien años de soledad", nemotecnico="1967", tipo="Realismo Mágico", longitud=417, autor_id=autor1.id),
        Libro(nombre="El amor en los tiempos del cólera", nemotecnico="1985", tipo="Novela", longitud=348, autor_id=autor1.id),
        Libro(nombre="Harry Potter y la Piedra Filosofal", nemotecnico="1997", tipo="Fantasía", longitud=223, autor_id=autor2.id),
        Libro(nombre="1984", nemotecnico="1949", tipo="Ciencia Ficción", longitud=328, autor_id=autor3.id),
        Libro(nombre="Rebelión en la granja", nemotecnico="1945", tipo="Sátira", longitud=112, autor_id=autor3.id)
    ]
    session.add_all(libros)
    
    usuario1 = Usuario(nombre="Estudiante Prueba", nemotecnico="estudiante@universidad.edu.co", tipo="Estudiante", longitud=3001234567)
    session.add(usuario1)
    session.commit()

    print("\n--- REGISTRANDO 2 PRÉSTAMOS ---")
    hoy = date.today()
    prestamo1 = Préstamo(
        nombre="Préstamo Regular", nemotecnico="FOL-001", tipo="Activo", longitud=7,
        fecha_prestamo=hoy, fecha_devolucion=hoy + timedelta(days=7),
        libro_id=libros[0].id, usuario_id=usuario1.id
    )
    
    prestamo2 = Préstamo(
        nombre="Préstamo Regular", nemotecnico="FOL-002", tipo="Activo", longitud=7,
        fecha_prestamo=hoy - timedelta(days=15), fecha_devolucion=hoy - timedelta(days=8),
        libro_id=libros[3].id, usuario_id=usuario1.id
    )
    session.add_all([prestamo1, prestamo2])
    session.commit()

    print("\n--- EJECUTANDO BÚSQUEDAS ---")
    busqueda_titulo = session.scalars(select(Libro).where(Libro.nombre.like("%amor%"))).all()
    print("1. Libros con 'amor' en el título:")
    for lib in busqueda_titulo:
        print(f"   - {lib.nombre}")

    busqueda_autor = session.scalars(select(Libro).join(Autor).where(Autor.nombre == "George Orwell")).all()
    print("\n2. Libros de George Orwell:")
    for lib in busqueda_autor:
        print(f"   - {lib.nombre} (Género: {lib.tipo})")
        
    print("\n--- CONSULTAS AVANZADAS ---")
    prestamos_vencidos = session.scalars(
        select(Préstamo)
        .where(Préstamo.fecha_devolucion < date.today())
        .where(Préstamo.tipo == "Activo")
    ).all()
    
    print("3. Préstamos Vencidos:")
    for p in prestamos_vencidos:
        print(f"   - El folio {p.nemotecnico} del libro ID {p.libro_id} debió devolverse el {p.fecha_devolucion}.")
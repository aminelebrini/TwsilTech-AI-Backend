-- 1. Custom ENUM Types
CREATE TYPE statut_colis AS ENUM (
    'CREATION',
    'COLLECTE',
    'STOCKAGE',
    'TRANSIT',
    'LIVRAISON'
);

CREATE TYPE priorite_colis AS ENUM (
    'BASSE',
    'NORMALE',
    'HAUTE',
    'URGENTE'
);

-- 2. Table: Zone
CREATE TABLE zone (
    id SERIAL PRIMARY KEY,
    nom VARCHAR(100) NOT NULL UNIQUE,
    code_postal VARCHAR(20) NOT NULL
);

-- 3. Table: Livreur
CREATE TABLE livreur (
    id SERIAL PRIMARY KEY,
    nom VARCHAR(100) NOT NULL,
    prenom VARCHAR(100) NOT NULL,
    telephone VARCHAR(20) NOT NULL UNIQUE,
    vehicule VARCHAR(100) NOT NULL,
    id_zone INTEGER NOT NULL,
    CONSTRAINT fk_livreur_zone
        FOREIGN KEY (id_zone)
        REFERENCES zone(id)
        ON DELETE RESTRICT
);

-- 4. Table: ClientExpediteur
CREATE TABLE client_expediteur (
    id SERIAL PRIMARY KEY,
    nom VARCHAR(100) NOT NULL,
    prenom VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    telephone VARCHAR(20) NOT NULL UNIQUE,
    adresse TEXT NOT NULL
);

-- 5. Table: Destinataire
CREATE TABLE destinataire (
    id SERIAL PRIMARY KEY,
    nom VARCHAR(100) NOT NULL,
    prenom VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL,
    telephone VARCHAR(20) NOT NULL,
    adresse TEXT NOT NULL
);

-- 6. Table: Colis
CREATE TABLE colis (
    id SERIAL PRIMARY KEY,
    numerosuivi VARCHAR(50) NOT NULL UNIQUE,
    description TEXT NOT NULL,
    poids NUMERIC(10, 2) NOT NULL CHECK (poids > 0),
    statut statut_colis NOT NULL DEFAULT 'CREATION',
    priorite priorite_colis NOT NULL DEFAULT 'NORMALE',
    villedestination VARCHAR(100) NOT NULL,
    idlivreur INTEGER NULL,
    idclientexpediteur INTEGER NOT NULL,
    iddestinataire INTEGER NOT NULL,
    idzone INTEGER NOT NULL,
    cheminpreuvelivraison VARCHAR(255) NULL,
    datecreation TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_colis_livreur
        FOREIGN KEY (idlivreur)
        REFERENCES livreur(id)
        ON DELETE SET NULL,
    CONSTRAINT fk_colis_clientexpediteur
        FOREIGN KEY (idclientexpediteur)
        REFERENCES client_expediteur(id)
        ON DELETE RESTRICT,
    CONSTRAINT fk_colis_destinataire
        FOREIGN KEY (iddestinataire)
        REFERENCES destinataire(id)
        ON DELETE RESTRICT,
    CONSTRAINT fk_colis_zone
        FOREIGN KEY (idzone)
        REFERENCES zone(id)
        ON DELETE RESTRICT,

    -- Business Rule: Delivered parcel must have proof of delivery
    CONSTRAINT chk_preuve_livraison
        CHECK (statut <> 'LIVRAISON' OR cheminpreuvelivraison IS NOT NULL)
);

-- 7. Table: HistoriqueLivraison
CREATE TABLE historique_livraison (
    id SERIAL PRIMARY KEY,
    idcolis INTEGER NOT NULL,
    statut statut_colis NOT NULL,
    datechangement TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    commentaire TEXT NULL,

    CONSTRAINT fk_historique_colis
        FOREIGN KEY (idcolis)
        REFERENCES colis(id)
        ON DELETE CASCADE
);

-- 8. Indexes for Search, Filtering & Foreign Keys
CREATE INDEX idx_colis_numerosuivi ON colis(numerosuivi);
CREATE INDEX idx_colis_statut ON colis(statut);
CREATE INDEX idx_colis_priorite ON colis(priorite);
CREATE INDEX idx_colis_villedestination ON colis(villedestination);
CREATE INDEX idx_colis_idzone ON colis(idzone);
CREATE INDEX idx_colis_idlivreur ON colis(idlivreur);
CREATE INDEX idx_colis_idclientexpediteur ON colis(idclientexpediteur);
CREATE INDEX idx_historique_idcolis ON historique_livraison(idcolis);
CREATE INDEX idx_livreur_id_zone ON livreur(id_zone);
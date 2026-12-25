*** Settings ***
Documentation    Fiche Robot du test SYS_COM_TOME9_003.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_2}    SSS_TOME9_REQ_001
${exigences_cas_4}    SSS_TOME9_REQ_082
${exigences_cas_6}    SSS_TOME9_REQ_002
${exigences_cas_9}    SSS_TOME9_REQ_148
${exigences_cas_11}    SSS_TOME9_REQ_124 SSS_TOME9_REQ_047
${exigences_cas_12}    SSS_TOME9_REQ_147
${exigences_cas_13}    SSS_TOME9_REQ_032

*** Test Cases ***
Contrôler les journaux 1
    Documentation    @author: J. Martin
    ...    @writingStatus: brouillon
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: SSS_TOME9_REQ_145 SSS_TOME9_REQ_112 SSS_TOME9_REQ_057
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur
    Lancer le scénario nominal

Contrôler les journaux 2
    Documentation    @requirements: ${exigences_cas_2}
    Contrôler les journaux
    Couper puis rétablir la liaison    ${DELAI}
    Rejouer la séquence opérateur    ${DELAI}

Lancer le scénario nominal 3
    Documentation    @author: L. Petit
    ...    @writingStatus: validé
    ...    @requirements: SSS_TOME9_REQ_120
    Vérifier l'affichage de l'IHM
    Contrôler les journaux    ${DELAI}

Lancer le scénario nominal 4
    Documentation    @requirements: ${exigences_cas_4}
    Couper puis rétablir la liaison
    Provoquer le cas dégradé

Lancer le scénario nominal 5
    Documentation    @requirements: SSS_TOME9_REQ_047
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM    ${DELAI}

Rejouer la séquence opérateur 6
    Documentation    @requirements: ${exigences_cas_6}
    Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 7
    Documentation    @author: P. Durand
    ...    @requirements: SSS_TOME9_REQ_046 SSS_TOME9_REQ_002
    ...    @writingStatus: relu
    Provoquer le cas dégradé
    Lancer le scénario nominal
    Provoquer le cas dégradé

Couper puis rétablir la liaison 8
    Documentation    @requirements: SSS_TOME9_REQ_057
    ...    @author: P. Durand
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    Couper puis rétablir la liaison    ${DELAI}

Vérifier l'affichage de l'IHM 9
    Documentation    @requirements: ${exigences_cas_9} SSS_TOME9_REQ_120
    Couper puis rétablir la liaison    ${DELAI}

Contrôler les journaux 10
    Documentation    @author: P. Durand
    ...    @requirements: SSS_TOME9_REQ_014
    ...    @writingStatus: validé
    Contrôler les journaux
    Provoquer le cas dégradé    ${DELAI}
    Lancer le scénario nominal

Provoquer le cas dégradé 11
    Documentation    @requirements: ${exigences_cas_11}
    ...    @author: C. Bernard
    ...    @writingStatus: validé
    Rejouer la séquence opérateur    ${DELAI}
    Vérifier l'affichage de l'IHM    ${DELAI}

Rejouer la séquence opérateur 12
    Documentation    @author: C. Bernard
    ...    @requirements: ${exigences_cas_12}
    ...    @writingStatus: validé
    ...    @comment: cas limite
    Contrôler les journaux

Contrôler les journaux 13
    Documentation    @requirements: ${exigences_cas_13}
    Provoquer le cas dégradé    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal

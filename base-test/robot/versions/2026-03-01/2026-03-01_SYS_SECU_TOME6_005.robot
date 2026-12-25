*** Settings ***
Documentation    @title: Fiche Robot du test SYS_SECU_TOME6_005
...    @author: M. Moreau
...    @writingStatus: brouillon
...    @comment: cas limite
...    @requirements: SSS_TOME6_REQ_041, ${exigences_cas_2}, SSS_TOME6_REQ_137, ${exigences_cas_3},
...    SSS_TOME6_REQ_126, SSS_TOME6_REQ_116, SSS_TOME6_REQ_131, SSS_TOME6_REQ_012,
...    ${exigences_cas_7}, SSS_TOME6_REQ_037, SSS_TOME6_REQ_016, SSS_TOME6_REQ_095
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_2}    SSS_TOME6_REQ_026
${base_cas_3}    SSS_TOME6_REQ_049
${exigences_cas_3}    ${base_cas_3}
${exigences_cas_7}    SSS_TOME6_REQ_126
${exigences_cas_8}    SSS_TOME6_REQ_137

*** Test Cases ***
Rejouer la séquence opérateur 1
    Lancer le scénario nominal
    Contrôler les journaux    requirements=SSS_TOME6_REQ_041
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 2
    Rejouer la séquence opérateur    requirements=${exigences_cas_2}, SSS_TOME6_REQ_137    retries=3

Rejouer la séquence opérateur 3
    Vérifier l'affichage de l'IHM    ${DELAI}
    Rejouer la séquence opérateur    ${DELAI}    requirements=${exigences_cas_3},SSS_TOME6_REQ_126    timeout=30
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 4
    Lancer le scénario nominal    requirements=SSS_TOME6_REQ_116
    Contrôler les journaux

Provoquer le cas dégradé 5
    Lancer le scénario nominal    requirements=SSS_TOME6_REQ_131
    Provoquer le cas dégradé

Provoquer le cas dégradé 6
    Rejouer la séquence opérateur
    ...    requirements=SSS_TOME6_REQ_012
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 7
    Lancer le scénario nominal
    ...    requirements=${exigences_cas_7}    timeout=30

Rejouer la séquence opérateur 8
    Rejouer la séquence opérateur    ${DELAI}    requirements=${exigences_cas_8}

Vérifier l'affichage de l'IHM 9
    Lancer le scénario nominal    ${DELAI}
    Provoquer le cas dégradé    ${DELAI}    requirements=SSS_TOME6_REQ_037

Vérifier l'affichage de l'IHM 10
    Lancer le scénario nominal    ${DELAI}    requirements=SSS_TOME6_REQ_016    mode=nominal

Lancer le scénario nominal 11
    Couper puis rétablir la liaison    requirements=SSS_TOME6_REQ_095,SSS_TOME6_REQ_016

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal

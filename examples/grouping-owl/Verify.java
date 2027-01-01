import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import org.semanticweb.HermiT.ReasonerFactory;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.io.StringDocumentSource;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.owlapi.profiles.OWLProfileReport;
import org.semanticweb.owlapi.reasoner.OWLReasoner;

class Verify {
    static void require(boolean ok, String message) {
        if (!ok) throw new AssertionError(message);
    }

    // Each section contains one OWL functional-syntax axiom per line.
    static Map<String, OWLOntology> readCases(Path path) throws Exception {
        List<String> prefixes = new ArrayList<>();
        Map<String, List<String>> sections = new HashMap<>();
        List<String> lines = prefixes;
        for (String line : Files.readAllLines(path)) {
            if (line.isBlank() || line.startsWith("#")) continue;
            if (line.startsWith("[")) {
                lines = new ArrayList<>();
                sections.put(line.substring(1, line.length() - 1), lines);
            } else {
                lines.add(line);
            }
        }
        Map<String, OWLOntology> ontologies = new HashMap<>();
        for (var section : sections.entrySet()) {
            String doc = String.join("\n", prefixes) + "\nOntology(\n"
                       + String.join("\n", section.getValue()) + "\n)";
            ontologies.put(section.getKey(), OWLManager.createOWLOntologyManager()
                .loadOntologyFromOntologyDocument(new StringDocumentSource(doc)));
        }
        return ontologies;
    }

    public static void main(String[] args) throws Exception {
        OWLOntologyManager manager = OWLManager.createOWLOntologyManager();
        OWLOntology compiled = manager.loadOntologyFromOntologyDocument(new File(args[0]));
        OWLProfileReport profile = new OWL2DLProfile().checkOntology(compiled);
        require(profile.isInProfile(), profile.toString());
        var cases = readCases(Path.of(args[1]));
        manager.addAxioms(compiled, cases.get("premises").getAxioms());
        OWLReasoner reasoner = new ReasonerFactory().createReasoner(compiled);
        try {
            require(reasoner.isConsistent(), "inconsistent ontology with premises");
            for (OWLClass cls : compiled.getClassesInSignature()) {
                require(reasoner.isSatisfiable(cls), "unsatisfiable class " + cls);
            }
            for (String section : List.of("entailed", "not entailed")) {
                var queries = cases.get(section).getLogicalAxioms();
                require(!queries.isEmpty(), "empty query section");
                for (OWLAxiom axiom : queries) {
                    require(reasoner.isEntailed(axiom) == section.equals("entailed"),
                            "expected " + section + ": " + axiom);
                }
                System.out.println(queries.size() + " " + section);
            }
            System.out.println("OWL 2 DL, consistent, " + compiled.getClassesInSignature().size()
                    + " satisfiable named classes; " + reasoner.getReasonerName() + " "
                    + reasoner.getReasonerVersion());
        } finally {
            reasoner.dispose();
        }
    }
}
